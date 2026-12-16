"""
Hybrid Knowledge Base Indexer:
- Dense Retrieval Index: BAAI/bge-m3 embeddings stored in Qdrant (embedded disk or server URL)
- Sparse Retrieval Index: BM25 (bm25s) with Indonesian Sastrawi stemming + Sanskrit term preservation
- Full lifecycle synchronization: duplicate SHA-256 detection, progress tracking, re-indexing, deletion sync
"""

from functools import lru_cache
import hashlib
import json
import logging
import os
import re
import threading
import uuid
from typing import Any, Dict, List, Optional, Tuple

os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("USE_TORCH", "1")

import bm25s
import numpy as np
from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from sentence_transformers import SentenceTransformer
from sqlalchemy.orm import Session
import torch

# Keep CPU thread footprint low for lightweight free-tier cloud containers
torch.set_num_threads(min(2, os.cpu_count() or 2))

from app.core.config import resolve_hf_model_path, settings
from app.db.models import Document, DocumentChunk, RAGConfiguration
from app.services.ingestion.chunker import (
    classify_document_category,
    classify_pillar,
    semantic_chunk_pages,
)
from app.services.ingestion.extractor import extract_document_pages

logger = logging.getLogger("vidya.indexer")

ID_STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "ini", "itu", "atau", "untuk", "pada",
    "dengan", "adalah", "sebagai", "dalam", "oleh", "tidak", "bukan", "akan",
    "telah", "sudah", "dapat", "bisa", "juga", "serta", "agar", "supaya",
    "karena", "sehingga", "namun", "tetapi", "para", "tersebut", "sebuah",
    "suatu", "apa", "bagaimana", "mengapa", "siapa", "kapan", "mana",
}

PROTECTED_SANSKRIT_TERMS = {
    "tri", "hita", "karana", "parahyangan", "pawongan", "palemahan", "tattwa",
    "susila", "acara", "sraddha", "bhakti", "yadnya", "satvika", "cakra",
    "bhagavad", "gita", "upanishad", "chandogya", "isha", "isavasyam", "veda",
    "atharvaveda", "yajurveda", "sarasamuccaya", "lontar", "subak", "tumpek",
    "wariga", "nyepi", "amati", "geni", "karya", "lelungan", "lelanguan",
    "ahimsa", "manacika", "wacika", "kayika", "parisudha", "menyama", "braya",
    "vasudhaiva", "kutumbakam", "atman", "brahman", "karmaphala", "punarbhawa",
    "moksa", "purusartha", "dharma", "artha", "kama", "kertih", "wana", "danu",
    "segara", "bhumi", "sukta", "sama-darsinah", "advesta", "karuna",
}


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def slugify(value: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9\s-]", "", value.lower()).strip()
    s = re.sub(r"[\s_-]+", "-", s)
    return s[:260] or f"doc-{uuid.uuid4().hex[:8]}"


class IndonesianSanskritTokenizer:
    """Tokenizer preserving Sanskrit technical terms while stemming Indonesian inflections."""

    def __init__(self) -> None:
        factory = StemmerFactory()
        self._stemmer = factory.create_stemmer()
        self._stem_cache: Dict[str, str] = {}

    def _stem_word(self, word: str) -> str:
        if word in PROTECTED_SANSKRIT_TERMS or len(word) <= 3:
            return word
        cached = self._stem_cache.get(word)
        if cached is not None:
            return cached
        stemmed = self._stemmer.stem(word)
        self._stem_cache[word] = stemmed
        return stemmed

    def tokenize_text(self, text: str) -> List[str]:
        raw_tokens = re.findall(r"[a-zA-Z0-9-]+", text.lower())
        tokens: List[str] = []
        for tok in raw_tokens:
            tok = tok.strip("-")
            if len(tok) < 2 or tok in ID_STOPWORDS:
                continue
            tokens.append(tok)
            stemmed = self._stem_word(tok)
            if stemmed and stemmed != tok:
                tokens.append(stemmed)
        return tokens if tokens else ["kosong"]

    def tokenize_corpus(self, texts: List[str]) -> List[List[str]]:
        return [self.tokenize_text(t) for t in texts]


class HybridIndexEngine:
    """Thread-safe manager for BGE-M3 embeddings, Qdrant dense index, and BM25 sparse index."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._embedder: Optional[SentenceTransformer] = None
        self._embed_model_name: str = settings.EMBEDDING_MODEL_NAME
        self._embed_dim: Optional[int] = None
        self._qdrant: Optional[QdrantClient] = None
        self._collection_ready: bool = False
        self._tokenizer = IndonesianSanskritTokenizer()
        self._bm25: Optional[bm25s.BM25] = None
        self._bm25_chunk_ids: List[str] = []
        self._bm25_loaded = False

    def _get_embedder(self, model_name: Optional[str] = None) -> SentenceTransformer:
        target = model_name or settings.EMBEDDING_MODEL_NAME
        with self._lock:
            if self._embedder is None or self._embed_model_name != target:
                resolved_path = resolve_hf_model_path(target)
                logger.info(f"Loading dense embedding model (CPU lightweight): {target} -> {resolved_path}")
                self._embedder = SentenceTransformer(resolved_path, device="cpu")
                self._embed_model_name = target
                dim_fn = getattr(
                    self._embedder,
                    "get_embedding_dimension",
                    self._embedder.get_sentence_embedding_dimension,
                )
                self._embed_dim = dim_fn()
                self._encode_single_cached.cache_clear()
            return self._embedder

    @lru_cache(maxsize=256)
    def _encode_single_cached(self, text: str, model_name: str) -> Tuple[float, ...]:
        embedder = self._get_embedder(model_name)
        vec = embedder.encode(
            [text],
            normalize_embeddings=True,
            show_progress_bar=False,
        )[0]
        return tuple(float(x) for x in vec)

    def embed_query(self, query: str, model_name: Optional[str] = None) -> List[float]:
        target = model_name or settings.EMBEDDING_MODEL_NAME
        return list(self._encode_single_cached(query.strip(), target))

    def embed_passages(self, passages: List[str], model_name: Optional[str] = None) -> np.ndarray:
        embedder = self._get_embedder(model_name)
        return embedder.encode(
            passages,
            batch_size=16,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

    def get_qdrant(self) -> QdrantClient:
        with self._lock:
            if self._qdrant is None:
                if settings.QDRANT_URL:
                    self._qdrant = QdrantClient(
                        url=settings.QDRANT_URL,
                        api_key=settings.QDRANT_API_KEY or None,
                        timeout=30,
                    )
                else:
                    self._qdrant = QdrantClient(path=str(settings.resolved_qdrant_path))
                self._ensure_collection()
            return self._qdrant

    def _ensure_collection(self) -> None:
        client = self._qdrant
        if client is None or self._collection_ready:
            return
        embedder = self._get_embedder()
        dim_fn = getattr(
            embedder,
            "get_embedding_dimension",
            embedder.get_sentence_embedding_dimension,
        )
        dim = dim_fn() or 384
        collections = [c.name for c in client.get_collections().collections]

        if settings.QDRANT_COLLECTION in collections:
            try:
                info = client.get_collection(settings.QDRANT_COLLECTION)
                vec_cfg = info.config.params.vectors
                existing_dim = getattr(vec_cfg, "size", None)
                if existing_dim is None and isinstance(vec_cfg, dict):
                    first_v = next(iter(vec_cfg.values()), None)
                    existing_dim = getattr(first_v, "size", None) if first_v else None

                # Also verify actual stored point vector length (guards against Windows SQLite rmtree lock)
                pts, _ = client.scroll(
                    collection_name=settings.QDRANT_COLLECTION,
                    limit=1,
                    with_vectors=True,
                )
                if pts and isinstance(pts[0].vector, list):
                    existing_dim = len(pts[0].vector)

                if existing_dim is not None and int(existing_dim) != int(dim):
                    logger.warning(
                        f"Embedding dimension changed ({existing_dim} -> {dim}); recreating Qdrant collection '{settings.QDRANT_COLLECTION}'."
                    )
                    client.delete_collection(settings.QDRANT_COLLECTION)
                    if not settings.QDRANT_URL:
                        import shutil

                        client.close()
                        col_dir = settings.resolved_qdrant_path / "collection" / settings.QDRANT_COLLECTION
                        if col_dir.exists():
                            shutil.rmtree(col_dir, ignore_errors=True)
                        self._qdrant = QdrantClient(path=str(settings.resolved_qdrant_path))
                        client = self._qdrant
                    collections.remove(settings.QDRANT_COLLECTION)
            except Exception as exc:
                logger.warning(f"Could not inspect Qdrant collection dimension: {exc}")

        if settings.QDRANT_COLLECTION not in collections:
            client.create_collection(
                collection_name=settings.QDRANT_COLLECTION,
                vectors_config=qmodels.VectorParams(
                    size=dim,
                    distance=qmodels.Distance.COSINE,
                ),
            )

        # Qdrant Cloud strict mode requires explicit KEYWORD payload indexes for filtered queries & deletes
        if settings.QDRANT_URL:
            for indexed_field in (
                "document_id",
                "pillar",
                "primary_pillar",
                "category",
                "verification_status",
                "source_type",
            ):
                try:
                    client.create_payload_index(
                        collection_name=settings.QDRANT_COLLECTION,
                        field_name=indexed_field,
                        field_schema=qmodels.PayloadSchemaType.KEYWORD,
                    )
                except Exception:
                    pass

        self._collection_ready = True

    def upsert_chunks_dense(self, chunks: List[DocumentChunk], doc: Document) -> None:
        if not chunks:
            return
        client = self.get_qdrant()
        self._ensure_collection()
        texts = [
            f"{doc.title} | {c.section_title or doc.category}\n{c.content}"
            for c in chunks
        ]
        vectors = self.embed_passages(texts)
        points: List[qmodels.PointStruct] = []
        for chunk, vec in zip(chunks, vectors):
            points.append(
                qmodels.PointStruct(
                    id=chunk.vector_id,
                    vector=vec.tolist(),
                    payload={
                        "chunk_id": chunk.id,
                        "document_id": doc.id,
                        "document_slug": doc.slug,
                        "title": doc.title,
                        "author": doc.author or "",
                        "category": doc.category,
                        "pillar": chunk.pillar,
                        "primary_pillar": doc.primary_pillar,
                        "source_type": doc.source_type,
                        "is_local_customary": doc.is_local_customary,
                        "verification_status": doc.verification_status,
                        "page_number": chunk.page_number,
                        "section_title": chunk.section_title or "",
                        "chunk_index": chunk.chunk_index,
                        "content": chunk.content,
                    },
                )
            )
        client.upsert(collection_name=settings.QDRANT_COLLECTION, points=points)

    def delete_document_dense(self, document_id: str) -> None:
        client = self.get_qdrant()
        self._ensure_collection()
        client.delete(
            collection_name=settings.QDRANT_COLLECTION,
            points_selector=qmodels.FilterSelector(
                filter=qmodels.Filter(
                    must=[
                        qmodels.FieldCondition(
                            key="document_id",
                            match=qmodels.MatchValue(value=document_id),
                        )
                    ]
                )
            ),
        )

    def search_dense(
        self,
        query: str,
        top_k: int = 8,
        pillar_filter: Optional[str] = None,
        strict_verified_only: bool = False,
    ) -> List[Dict[str, Any]]:
        client = self.get_qdrant()
        self._ensure_collection()
        qvec = self.embed_query(query)

        must_conditions: List[Any] = []
        if pillar_filter and pillar_filter not in ("all", "general", "comprehensive"):
            must_conditions.append(
                qmodels.FieldCondition(
                    key="pillar",
                    match=qmodels.MatchAny(any=[pillar_filter, "general"]),
                )
            )
        if strict_verified_only:
            must_conditions.append(
                qmodels.FieldCondition(
                    key="verification_status",
                    match=qmodels.MatchAny(any=["verified", "expert_reviewed"]),
                )
            )

        qfilter = qmodels.Filter(must=must_conditions) if must_conditions else None
        resp = client.query_points(
            collection_name=settings.QDRANT_COLLECTION,
            query=qvec,
            query_filter=qfilter,
            limit=top_k,
            with_payload=True,
        )
        hits: List[Dict[str, Any]] = []
        for rank, pt in enumerate(resp.points, start=1):
            payload = pt.payload or {}
            hits.append(
                {
                    "chunk_id": payload.get("chunk_id"),
                    "dense_score": float(pt.score),
                    "dense_rank": rank,
                    "payload": payload,
                }
            )
        return hits

    # --- Sparse BM25 Index ---
    def rebuild_sparse_index(self, db: Session) -> int:
        with self._lock:
            rows = (
                db.query(DocumentChunk, Document)
                .join(Document, DocumentChunk.document_id == Document.id)
                .filter(Document.indexing_status == "indexed")
                .order_by(DocumentChunk.id)
                .all()
            )
            bm25_dir = settings.resolved_bm25_path
            meta_file = bm25_dir / "chunk_ids.json"

            if not rows:
                self._bm25 = None
                self._bm25_chunk_ids = []
                self._bm25_loaded = True
                meta_file.write_text(json.dumps([]), encoding="utf-8")
                return 0

            corpus_texts: List[str] = []
            chunk_ids: List[str] = []
            for chunk, doc in rows:
                enriched_text = f"{doc.title} {doc.category} {chunk.section_title or ''} {chunk.content}"
                corpus_texts.append(enriched_text)
                chunk_ids.append(chunk.id)

            tokenized = self._tokenizer.tokenize_corpus(corpus_texts)
            retriever = bm25s.BM25()
            retriever.index(tokenized)
            retriever.save(str(bm25_dir / "model"))
            meta_file.write_text(json.dumps(chunk_ids), encoding="utf-8")

            self._bm25 = retriever
            self._bm25_chunk_ids = chunk_ids
            self._bm25_loaded = True
            return len(chunk_ids)

    def _ensure_sparse_loaded(self, db: Session) -> None:
        with self._lock:
            if self._bm25_loaded:
                return
            bm25_dir = settings.resolved_bm25_path
            meta_file = bm25_dir / "chunk_ids.json"
            model_dir = bm25_dir / "model"
            if meta_file.exists() and model_dir.exists():
                try:
                    chunk_ids = json.loads(meta_file.read_text(encoding="utf-8"))
                    if chunk_ids:
                        self._bm25 = bm25s.BM25.load(str(model_dir))
                        self._bm25_chunk_ids = chunk_ids
                        self._bm25_loaded = True
                        return
                except Exception as exc:
                    logger.warning(f"Rebuilding BM25 index after load fallback: {exc}")
            self.rebuild_sparse_index(db)

    def search_sparse(
        self,
        db: Session,
        query: str,
        top_k: int = 8,
        pillar_filter: Optional[str] = None,
        strict_verified_only: bool = False,
    ) -> List[Dict[str, Any]]:
        self._ensure_sparse_loaded(db)
        with self._lock:
            if self._bm25 is None or not self._bm25_chunk_ids:
                return []
            q_tokens = [self._tokenizer.tokenize_text(query)]
            k = min(max(top_k * 2, top_k), len(self._bm25_chunk_ids))
            results, scores = self._bm25.retrieve(q_tokens, k=k)
            doc_indices = results[0]
            doc_scores = scores[0]

            candidate_ids: List[str] = []
            score_map: Dict[str, float] = {}
            for idx, sc in zip(doc_indices, doc_scores):
                idx_int = int(idx)
                sc_float = float(sc)
                if sc_float <= 0 or idx_int < 0 or idx_int >= len(self._bm25_chunk_ids):
                    continue
                cid = self._bm25_chunk_ids[idx_int]
                candidate_ids.append(cid)
                score_map[cid] = sc_float

        if not candidate_ids:
            return []

        rows = (
            db.query(DocumentChunk, Document)
            .join(Document, DocumentChunk.document_id == Document.id)
            .filter(DocumentChunk.id.in_(candidate_ids))
            .all()
        )
        row_map = {c.id: (c, d) for c, d in rows}

        hits: List[Dict[str, Any]] = []
        rank = 1
        for cid in candidate_ids:
            if cid not in row_map:
                continue
            chunk, doc = row_map[cid]
            if pillar_filter and pillar_filter not in ("all", "general", "comprehensive"):
                if chunk.pillar not in (pillar_filter, "general") and doc.primary_pillar != pillar_filter:
                    continue
            if strict_verified_only and doc.verification_status not in ("verified", "expert_reviewed"):
                continue

            hits.append(
                {
                    "chunk_id": chunk.id,
                    "sparse_score": score_map[cid],
                    "sparse_rank": rank,
                    "payload": {
                        "chunk_id": chunk.id,
                        "document_id": doc.id,
                        "document_slug": doc.slug,
                        "title": doc.title,
                        "author": doc.author or "",
                        "category": doc.category,
                        "pillar": chunk.pillar,
                        "primary_pillar": doc.primary_pillar,
                        "source_type": doc.source_type,
                        "is_local_customary": doc.is_local_customary,
                        "verification_status": doc.verification_status,
                        "page_number": chunk.page_number,
                        "section_title": chunk.section_title or "",
                        "chunk_index": chunk.chunk_index,
                        "content": chunk.content,
                    },
                }
            )
            rank += 1
            if len(hits) >= top_k:
                break
        return hits

    def get_index_stats(self) -> Dict[str, Any]:
        dense_count = 0
        try:
            client = self.get_qdrant()
            info = client.get_collection(settings.QDRANT_COLLECTION)
            dense_count = info.points_count or 0
        except Exception:
            dense_count = 0
        return {
            "embedding_model": self._embed_model_name,
            "qdrant_collection": settings.QDRANT_COLLECTION,
            "qdrant_mode": "remote" if settings.QDRANT_URL else "embedded_disk",
            "dense_vectors_count": dense_count,
            "sparse_bm25_chunks_count": len(self._bm25_chunk_ids),
        }


hybrid_index_engine = HybridIndexEngine()


def get_or_create_rag_config(db: Session) -> RAGConfiguration:
    cfg = db.query(RAGConfiguration).filter(RAGConfiguration.id == 1).first()
    if not cfg:
        cfg = RAGConfiguration(
            id=1,
            embedding_model=settings.EMBEDDING_MODEL_NAME,
            reranker_model=settings.RERANKER_MODEL_NAME,
            top_k_dense=settings.RAG_TOP_K_DENSE,
            top_k_sparse=settings.RAG_TOP_K_SPARSE,
            rrf_k=settings.RAG_RRF_K,
            top_k_rerank=settings.RAG_TOP_K_RERANK,
            relevance_threshold=settings.RAG_RELEVANCE_THRESHOLD,
            chunk_size=settings.RAG_CHUNK_SIZE,
            chunk_overlap=settings.RAG_CHUNK_OVERLAP,
            max_retry_loops=settings.RAG_MAX_RETRY_LOOPS,
            llm_provider=settings.LLM_PROVIDER,
            llm_model=settings.OPENAI_MODEL,
            temperature=settings.LLM_TEMPERATURE,
        )
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    elif (
        cfg.embedding_model != settings.EMBEDDING_MODEL_NAME
        or cfg.reranker_model != settings.RERANKER_MODEL_NAME
    ):
        cfg.embedding_model = settings.EMBEDDING_MODEL_NAME
        cfg.reranker_model = settings.RERANKER_MODEL_NAME
        db.commit()
        db.refresh(cfg)
    return cfg


def ingest_document_bytes(
    db: Session,
    *,
    file_bytes: bytes,
    filename: str,
    title: str,
    category: Optional[str] = None,
    primary_pillar: Optional[str] = None,
    source_type: str = "academic_interpretation",
    is_local_customary: bool = False,
    author: Optional[str] = None,
    publisher: Optional[str] = None,
    publication_year: Optional[int] = None,
    summary: Optional[str] = None,
    provenance_notes: Optional[str] = None,
    verification_status: str = "pending",
    verified_by: Optional[str] = None,
    uploaded_by: Optional[str] = None,
    slug_override: Optional[str] = None,
    save_to_disk: bool = True,
    rebuild_bm25: bool = True,
) -> Document:
    """
    Full 10-stage Document Ingestion Pipeline:
    Upload -> Extraction -> Cleaning -> Classification -> Semantic Chunking ->
    Metadata Enrichment -> BGE-M3 Embedding -> Dense Qdrant Indexing -> Sparse BM25 Indexing -> Ready.
    """
    file_hash = compute_sha256(file_bytes)
    duplicate = db.query(Document).filter(Document.file_hash == file_hash).first()
    if duplicate:
        raise ValueError(
            f"Dokumen duplikat terdeteksi (SHA-256 cocok dengan '{duplicate.title}')."
        )

    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "txt"
    if ext not in ("pdf", "docx", "txt"):
        raise ValueError("Format dokumen harus berupa PDF, DOCX, atau TXT.")

    base_slug = slug_override or slugify(title)
    slug = base_slug
    counter = 1
    while db.query(Document).filter(Document.slug == slug).first() is not None:
        counter += 1
        slug = f"{base_slug}-{counter}"

    saved_path: Optional[str] = None
    if save_to_disk:
        dest = settings.resolved_upload_dir / f"{slug}.{ext}"
        dest.write_bytes(file_bytes)
        saved_path = str(dest)

    doc = Document(
        title=title.strip(),
        slug=slug,
        filename=filename,
        file_path=saved_path,
        file_type=ext,
        file_hash=file_hash,
        file_size=len(file_bytes),
        category=category or "Tri Hita Karana literature",
        primary_pillar=primary_pillar or "general",
        source_type=source_type,
        is_local_customary=is_local_customary,
        author=author,
        publisher=publisher,
        publication_year=publication_year,
        summary=summary,
        provenance_notes=provenance_notes,
        verification_status=verification_status,
        verified_by=verified_by,
        uploaded_by=uploaded_by,
        indexing_status="processing",
        indexing_progress=15,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    try:
        # 1-3. Extraction & Cleaning
        pages = extract_document_pages(file_bytes, ext)
        if not pages:
            raise ValueError("Tidak ada teks terbaca yang dapat diekstraksi dari dokumen.")

        full_text_sample = "\n".join(p.text for p in pages[:3])
        # 4. Automatic Classification if unspecified
        if not category:
            doc.category = classify_document_category(full_text_sample)
        if not primary_pillar or primary_pillar == "auto":
            detected_pillar, _ = classify_pillar(full_text_sample, "general")
            doc.primary_pillar = detected_pillar

        doc.page_count = len(pages)
        doc.indexing_progress = 45
        db.commit()

        # 5-6. Semantic Chunking & Metadata Enrichment
        cfg = get_or_create_rag_config(db)
        doc_meta = {
            "document_id": doc.id,
            "title": doc.title,
            "category": doc.category,
            "primary_pillar": doc.primary_pillar,
            "source_type": doc.source_type,
            "is_local_customary": doc.is_local_customary,
            "verification_status": doc.verification_status,
        }
        sem_chunks = semantic_chunk_pages(
            pages,
            doc_metadata=doc_meta,
            chunk_size=cfg.chunk_size,
            chunk_overlap=cfg.chunk_overlap,
        )
        if not sem_chunks:
            raise ValueError("Gagal membentuk potongan teks semantik dari dokumen.")

        orm_chunks: List[DocumentChunk] = []
        for sc in sem_chunks:
            orm_chunks.append(
                DocumentChunk(
                    id=str(uuid.uuid4()),
                    document_id=doc.id,
                    chunk_index=sc.chunk_index,
                    page_number=sc.page_number,
                    section_title=sc.section_title,
                    content=sc.content,
                    token_count=sc.token_count,
                    pillar=sc.pillar,
                    category=doc.category,
                    source_type=doc.source_type,
                    vector_id=str(uuid.uuid4()),
                    metadata_json=sc.metadata,
                )
            )
        db.add_all(orm_chunks)
        doc.indexing_progress = 75
        db.commit()

        # 7-8. Embedding Generation & Dense Qdrant Indexing
        hybrid_index_engine.upsert_chunks_dense(orm_chunks, doc)

        doc.chunk_count = len(orm_chunks)
        doc.indexing_status = "indexed"
        doc.indexing_progress = 100
        doc.error_message = None
        db.commit()

        # 9-10. Sparse BM25 Synchronization
        if rebuild_bm25:
            hybrid_index_engine.rebuild_sparse_index(db)

        db.refresh(doc)
        return doc

    except Exception as exc:
        logger.exception(f"Ingestion error for document {doc.id}: {exc}")
        doc.indexing_status = "failed"
        doc.error_message = str(exc)
        db.commit()
        raise


def reindex_existing_document(db: Session, doc: Document) -> Document:
    """Re-chunk and re-embed an existing document using current RAG configuration."""
    if doc.file_path:
        from pathlib import Path

        p = Path(doc.file_path)
        if p.exists():
            file_bytes = p.read_bytes()
        else:
            file_bytes = "\n\n".join(
                f"[HALAMAN {c.page_number}]\n{c.content}" for c in doc.chunks
            ).encode("utf-8")
    else:
        file_bytes = "\n\n".join(
            f"[HALAMAN {c.page_number}]\n{c.content}" for c in doc.chunks
        ).encode("utf-8")

    hybrid_index_engine.delete_document_dense(doc.id)
    db.query(DocumentChunk).filter(DocumentChunk.document_id == doc.id).delete()
    doc.indexing_status = "processing"
    doc.indexing_progress = 30
    db.commit()

    pages = extract_document_pages(file_bytes, doc.file_type if doc.file_path else "txt")
    cfg = get_or_create_rag_config(db)
    sem_chunks = semantic_chunk_pages(
        pages,
        doc_metadata={
            "document_id": doc.id,
            "title": doc.title,
            "category": doc.category,
            "primary_pillar": doc.primary_pillar,
            "source_type": doc.source_type,
            "is_local_customary": doc.is_local_customary,
            "verification_status": doc.verification_status,
        },
        chunk_size=cfg.chunk_size,
        chunk_overlap=cfg.chunk_overlap,
    )
    orm_chunks: List[DocumentChunk] = []
    for sc in sem_chunks:
        orm_chunks.append(
            DocumentChunk(
                id=str(uuid.uuid4()),
                document_id=doc.id,
                chunk_index=sc.chunk_index,
                page_number=sc.page_number,
                section_title=sc.section_title,
                content=sc.content,
                token_count=sc.token_count,
                pillar=sc.pillar,
                category=doc.category,
                source_type=doc.source_type,
                vector_id=str(uuid.uuid4()),
                metadata_json=sc.metadata,
            )
        )
    db.add_all(orm_chunks)
    db.commit()

    hybrid_index_engine.upsert_chunks_dense(orm_chunks, doc)
    doc.chunk_count = len(orm_chunks)
    doc.page_count = len(pages)
    doc.indexing_status = "indexed"
    doc.indexing_progress = 100
    doc.error_message = None
    db.commit()

    hybrid_index_engine.rebuild_sparse_index(db)
    db.refresh(doc)
    return doc


def delete_document_synchronized(db: Session, doc: Document) -> None:
    """Delete document from Qdrant dense store, relational DB, disk upload, and synchronize BM25."""
    doc_id = doc.id
    file_path = doc.file_path
    hybrid_index_engine.delete_document_dense(doc_id)
    db.delete(doc)
    db.commit()
    if file_path:
        from pathlib import Path

        p = Path(file_path)
        if p.exists():
            try:
                p.unlink()
            except OSError:
                pass
    hybrid_index_engine.rebuild_sparse_index(db)
