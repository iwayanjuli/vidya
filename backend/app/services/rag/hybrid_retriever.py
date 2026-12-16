"""
Stages 4–6 of VIDYA Advanced RAG:
4. Hybrid Retrieval (Dense BGE-M3 + Sparse BM25 combined via Reciprocal Rank Fusion [RRF])
5. Cross-Encoder Reranking (BAAI/bge-reranker-base with calibrated sigmoid score & Top-K threshold)
6. Contextual Compression (Extracts query-relevant sentences while preserving sloka quotes,
   essential qualifications, source provenance, and page metadata)
"""

from dataclasses import dataclass
import logging
import math
import os
import re
import threading
from typing import Any, Dict, List, Optional, Tuple

os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("USE_TORCH", "1")

from sentence_transformers import CrossEncoder
from sqlalchemy.orm import Session

from app.core.config import resolve_hf_model_path, settings
from app.services.ingestion.indexer import hybrid_index_engine

logger = logging.getLogger("vidya.retriever")


@dataclass
class RetrievedPassage:
    chunk_id: str
    document_id: str
    document_slug: str
    title: str
    author: str
    category: str
    pillar: str
    source_type: str
    is_local_customary: bool
    verification_status: str
    page_number: int
    section_title: str
    raw_content: str
    compressed_content: str
    dense_score: float = 0.0
    sparse_score: float = 0.0
    rrf_score: float = 0.0
    rerank_score: float = 0.0
    dense_rank: Optional[int] = None
    sparse_rank: Optional[int] = None


class CrossEncoderRerankerService:
    """Thread-safe lazy loader for Cross-Encoder reranking model."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._model: Optional[CrossEncoder] = None
        self._model_name: str = settings.RERANKER_MODEL_NAME

    def _get_model(self, model_name: Optional[str] = None) -> CrossEncoder:
        target = model_name or settings.RERANKER_MODEL_NAME
        with self._lock:
            if self._model is None or self._model_name != target:
                resolved_path = resolve_hf_model_path(target)
                logger.info(f"Loading Cross-Encoder Reranker (CPU lightweight): {target} -> {resolved_path}")
                self._model = CrossEncoder(resolved_path, device="cpu")
                self._model_name = target
            return self._model

    def rerank(
        self,
        query: str,
        candidates: List[RetrievedPassage],
        top_k: int = 5,
        relevance_threshold: float = 0.15,
        model_name: Optional[str] = None,
    ) -> List[RetrievedPassage]:
        if not candidates:
            return []
        reranker = self._get_model(model_name)
        pairs: List[Tuple[str, str]] = [
            (query, f"{c.title} ({c.section_title}): {c.raw_content}")
            for c in candidates
        ]
        raw_logits = reranker.predict(pairs, show_progress_bar=False)
        max_sparse = max((c.sparse_score for c in candidates), default=0.0)

        scored: List[RetrievedPassage] = []
        for cand, logit in zip(candidates, raw_logits):
            val = float(logit)
            ce_prob = 1.0 / (1.0 + math.exp(-val))
            # Calibrate multilingual MiniLM / BGE cosine [0.22..0.75] -> [0..1]
            dense_cal = max(0.0, min(1.0, (cand.dense_score - 0.22) / 0.50))
            sparse_cal = (cand.sparse_score / max_sparse) if max_sparse > 0 else 0.0
            # Multilingual hybrid rerank score combining Dense + Cross-Encoder + BM25 lexical evidence
            blended = (0.52 * dense_cal) + (0.30 * ce_prob) + (0.18 * sparse_cal)
            cand.rerank_score = round(blended, 4)
            if cand.rerank_score >= relevance_threshold:
                scored.append(cand)

        scored.sort(key=lambda x: (x.rerank_score, x.rrf_score), reverse=True)
        return scored[:top_k]


reranker_service = CrossEncoderRerankerService()


def reciprocal_rank_fusion(
    dense_hits: List[Dict[str, Any]],
    sparse_hits: List[Dict[str, Any]],
    rrf_k: int = 60,
) -> List[RetrievedPassage]:
    """
    Combine Dense BGE-M3 and Sparse BM25 ranked lists via Reciprocal Rank Fusion:
    RRF(d) = 1 / (k + rank_dense(d)) + 1 / (k + rank_sparse(d))
    """
    merged: Dict[str, RetrievedPassage] = {}

    for hit in dense_hits:
        cid = hit.get("chunk_id")
        if not cid:
            continue
        p = hit["payload"]
        rank = hit["dense_rank"]
        rrf_contrib = 1.0 / (rrf_k + rank)
        merged[cid] = RetrievedPassage(
            chunk_id=cid,
            document_id=p.get("document_id", ""),
            document_slug=p.get("document_slug", ""),
            title=p.get("title", ""),
            author=p.get("author", ""),
            category=p.get("category", ""),
            pillar=p.get("pillar", "general"),
            source_type=p.get("source_type", "academic_interpretation"),
            is_local_customary=bool(p.get("is_local_customary", False)),
            verification_status=p.get("verification_status", "verified"),
            page_number=int(p.get("page_number", 1)),
            section_title=p.get("section_title", ""),
            raw_content=p.get("content", ""),
            compressed_content=p.get("content", ""),
            dense_score=round(float(hit["dense_score"]), 4),
            rrf_score=rrf_contrib,
            dense_rank=rank,
        )

    for hit in sparse_hits:
        cid = hit.get("chunk_id")
        if not cid:
            continue
        p = hit["payload"]
        rank = hit["sparse_rank"]
        rrf_contrib = 1.0 / (rrf_k + rank)
        if cid in merged:
            merged[cid].sparse_score = round(float(hit["sparse_score"]), 4)
            merged[cid].sparse_rank = rank
            merged[cid].rrf_score += rrf_contrib
        else:
            merged[cid] = RetrievedPassage(
                chunk_id=cid,
                document_id=p.get("document_id", ""),
                document_slug=p.get("document_slug", ""),
                title=p.get("title", ""),
                author=p.get("author", ""),
                category=p.get("category", ""),
                pillar=p.get("pillar", "general"),
                source_type=p.get("source_type", "academic_interpretation"),
                is_local_customary=bool(p.get("is_local_customary", False)),
                verification_status=p.get("verification_status", "verified"),
                page_number=int(p.get("page_number", 1)),
                section_title=p.get("section_title", ""),
                raw_content=p.get("content", ""),
                compressed_content=p.get("content", ""),
                sparse_score=round(float(hit["sparse_score"]), 4),
                rrf_score=rrf_contrib,
                sparse_rank=rank,
            )

    fused = list(merged.values())
    for item in fused:
        item.rrf_score = round(item.rrf_score, 6)
        # Default rerank_score fallback if reranking is disabled in config
        item.rerank_score = round(min(1.0, max(item.dense_score, item.rrf_score * 30.0)), 4)

    fused.sort(key=lambda x: x.rrf_score, reverse=True)
    return fused


def compress_passage_context(query: str, passage: RetrievedPassage, max_chars: int = 720) -> str:
    """
    Stage 6 — Contextual Compression:
    Reduces off-topic sentences in long passages while strictly preserving:
    - Scriptural quotes, Sloka/Mantra headers, and 'Terjemahan:' lines
    - Essential governance qualifications ('Catatan Tata Kelola', 'desa-kala-patra', 'bukan ukuran')
    - Neighbouring philosophical context sentences
    """
    raw = passage.raw_content.strip()
    if len(raw) <= max_chars:
        return raw

    q_terms = {
        w for w in re.findall(r"[a-zA-Z0-9-]+", query.lower())
        if len(w) >= 3
    }
    must_preserve_markers = (
        "sloka", "mantra", "terjemahan:", "makna filosofis", "catatan tata kelola",
        "desa-kala-patra", "upanishad", "bhagavad gita", "atharvaveda", "yajurveda",
        "sarasamuccaya", '"',
    )

    sentences = re.split(r"(?<=[.!?])\s+|\n+", raw)
    scored_sents: List[Tuple[int, float, str]] = []
    for idx, sent in enumerate(sentences):
        s_clean = sent.strip()
        if not s_clean:
            continue
        s_low = s_clean.lower()
        overlap = sum(1.0 for t in q_terms if t in s_low)
        if any(m in s_low for m in must_preserve_markers):
            overlap += 2.5
        if idx == 0:
            overlap += 0.8
        scored_sents.append((idx, overlap, s_clean))

    scored_sents.sort(key=lambda x: x[1], reverse=True)
    selected: List[Tuple[int, str]] = []
    acc_len = 0
    for idx, sc, s_clean in scored_sents:
        if acc_len + len(s_clean) + 2 > max_chars and selected:
            continue
        selected.append((idx, s_clean))
        acc_len += len(s_clean) + 2

    # Restore original reading order so philosophical reasoning stays coherent
    selected.sort(key=lambda x: x[0])
    compressed = " ".join(s for _, s in selected).strip()
    return compressed or raw[:max_chars]


def execute_hybrid_retrieval(
    db: Session,
    *,
    resolved_query: str,
    dense_query: str,
    sparse_query: str,
    pillar_filter: Optional[str] = None,
    top_k_dense: int = 8,
    top_k_sparse: int = 8,
    rrf_k: int = 60,
    top_k_rerank: int = 5,
    relevance_threshold: float = 0.15,
    enable_reranking: bool = True,
    enable_compression: bool = True,
    strict_verified_only: bool = False,
    reranker_model: Optional[str] = None,
) -> Tuple[List[RetrievedPassage], Dict[str, Any]]:
    dense_hits = hybrid_index_engine.search_dense(
        query=dense_query,
        top_k=top_k_dense,
        pillar_filter=pillar_filter,
        strict_verified_only=strict_verified_only,
    )
    sparse_hits = hybrid_index_engine.search_sparse(
        db=db,
        query=sparse_query,
        top_k=top_k_sparse,
        pillar_filter=pillar_filter,
        strict_verified_only=strict_verified_only,
    )

    fused_candidates = reciprocal_rank_fusion(
        dense_hits=dense_hits,
        sparse_hits=sparse_hits,
        rrf_k=rrf_k,
    )

    if enable_reranking and fused_candidates:
        reranked = reranker_service.rerank(
            query=resolved_query,
            candidates=fused_candidates[: max(top_k_rerank * 2, 10)],
            top_k=top_k_rerank,
            relevance_threshold=relevance_threshold,
            model_name=reranker_model,
        )
    else:
        reranked = [
            c for c in fused_candidates if c.rerank_score >= relevance_threshold
        ][:top_k_rerank]

    if enable_compression:
        for p in reranked:
            p.compressed_content = compress_passage_context(resolved_query, p)

    diagnostics = {
        "dense_hits_count": len(dense_hits),
        "sparse_hits_count": len(sparse_hits),
        "fused_candidates_count": len(fused_candidates),
        "reranked_kept_count": len(reranked),
        "top_rerank_score": reranked[0].rerank_score if reranked else 0.0,
    }
    return reranked, diagnostics
