"""Idempotent bootstrapper for VIDYA database and Hybrid RAG knowledge base."""

import logging
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.db.models import (
    Assessment,
    AssessmentQuestion,
    CaseStudy,
    DailyReflection,
    DharmaActivity,
    Document,
    LearningTopic,
    RAGConfiguration,
    User,
)
from app.seed.corpus_documents import SEED_CORPUS_DOCUMENTS
from app.seed.educational_content import (
    SEED_ASSESSMENTS,
    SEED_CASE_STUDIES,
    SEED_DAILY_REFLECTIONS,
    SEED_DHARMA_ACTIVITIES,
    SEED_LEARNING_TOPICS,
)
from app.services.ingestion.indexer import (
    get_or_create_rag_config,
    hybrid_index_engine,
    ingest_document_bytes,
    reindex_existing_document,
)

logger = logging.getLogger("vidya.seeder")


def seed_initial_data(db: Session, index_corpus: bool = True) -> None:
    prior_cfg = db.query(RAGConfiguration).filter(RAGConfiguration.id == 1).first()
    embedding_model_changed = bool(
        prior_cfg and prior_cfg.embedding_model != settings.EMBEDDING_MODEL_NAME
    )
    get_or_create_rag_config(db)

    # 1. Default Role Accounts
    default_users = [
        {
            "email": "admin@vidya.edu",
            "full_name": "Administrator VIDYA",
            "password": "VidyaAdmin2026!",
            "role": "admin",
            "knowledge_level": "advanced",
            "institution": "Pusat Teknologi Pendidikan Dharma",
        },
        {
            "email": "pakar@vidya.edu",
            "full_name": "Dr. Ida Bagus Dharmika, M.Fil.H.",
            "password": "VidyaPakar2026!",
            "role": "expert_reviewer",
            "knowledge_level": "advanced",
            "institution": "Dewan Pakar Kajian Teks & Filsafat Hindu",
        },
        {
            "email": "siswa@vidya.edu",
            "full_name": "Ni Putu Ayu Saraswati",
            "password": "VidyaSiswa2026!",
            "role": "learner",
            "knowledge_level": "intermediate",
            "institution": "Program Pascasarjana Ilmu Komputer & Pendidikan",
        },
    ]
    admin_user_id = None
    for u in default_users:
        existing = db.query(User).filter(User.email == u["email"]).first()
        if not existing:
            user = User(
                email=u["email"],
                full_name=u["full_name"],
                password_hash=hash_password(u["password"]),
                role=u["role"],
                knowledge_level=u["knowledge_level"],
                institution=u["institution"],
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            if u["role"] == "admin":
                admin_user_id = user.id
        else:
            if existing.role == "admin":
                admin_user_id = existing.id

    # 2. Daily Reflections
    if db.query(DailyReflection).count() == 0:
        for item in SEED_DAILY_REFLECTIONS:
            db.add(DailyReflection(**item))
        db.commit()

    # 3. Learning Topics (Parahyangan, Pawongan, Palemahan)
    for topic_data in SEED_LEARNING_TOPICS:
        if not db.query(LearningTopic).filter(LearningTopic.slug == topic_data["slug"]).first():
            db.add(LearningTopic(**topic_data))
    db.commit()

    # 4. Case-Based Learning
    for case_data in SEED_CASE_STUDIES:
        if not db.query(CaseStudy).filter(CaseStudy.slug == case_data["slug"]).first():
            db.add(CaseStudy(**case_data))
    db.commit()

    # 5. Assessments & Questions
    for assess_data in SEED_ASSESSMENTS:
        if not db.query(Assessment).filter(Assessment.slug == assess_data["slug"]).first():
            questions_raw = assess_data["questions"]
            assess_fields = {k: v for k, v in assess_data.items() if k != "questions"}
            assess = Assessment(**assess_fields)
            db.add(assess)
            db.commit()
            db.refresh(assess)
            for q in questions_raw:
                db.add(AssessmentQuestion(assessment_id=assess.id, **q))
            db.commit()

    # 6. Dharma Action Activities
    if db.query(DharmaActivity).count() == 0:
        for act in SEED_DHARMA_ACTIVITIES:
            db.add(DharmaActivity(**act))
        db.commit()

    # 7. Authoritative Knowledge Base Corpus Ingestion (Dense + Sparse BM25)
    if index_corpus:
        # Trigger Qdrant collection & vector dimension check up front
        hybrid_index_engine.get_qdrant()
        dense_count = hybrid_index_engine.get_index_stats()["dense_vectors_count"]
        existing_indexed_docs = (
            db.query(Document).filter(Document.indexing_status == "indexed").all()
        )
        if existing_indexed_docs and (dense_count == 0 or embedding_model_changed):
            logger.info(
                f"[VIDYA Seeder] Re-embedding {len(existing_indexed_docs)} existing documents for active embedding model '{get_or_create_rag_config(db).embedding_model}'..."
            )
            for doc_obj in existing_indexed_docs:
                reindex_existing_document(db, doc_obj)

        ingested_new = 0
        for doc_spec in SEED_CORPUS_DOCUMENTS:
            exists = db.query(Document).filter(Document.slug == doc_spec["slug"]).first()
            if exists and exists.indexing_status == "indexed":
                continue
            if exists and exists.indexing_status != "indexed":
                db.delete(exists)
                db.commit()

            raw_bytes = doc_spec["content"].encode("utf-8")
            ingest_document_bytes(
                db,
                file_bytes=raw_bytes,
                filename=doc_spec["filename"],
                title=doc_spec["title"],
                category=doc_spec["category"],
                primary_pillar=doc_spec["primary_pillar"],
                source_type=doc_spec["source_type"],
                is_local_customary=doc_spec["is_local_customary"],
                author=doc_spec["author"],
                publisher=doc_spec["publisher"],
                publication_year=doc_spec["publication_year"],
                summary=doc_spec["summary"],
                provenance_notes=doc_spec["provenance_notes"],
                verification_status=doc_spec["verification_status"],
                verified_by=doc_spec["verified_by"],
                uploaded_by=admin_user_id,
                slug_override=doc_spec["slug"],
                save_to_disk=True,
                rebuild_bm25=False,  # Rebuild once at end of batch for speed
            )
            ingested_new += 1

        if ingested_new > 0:
            total_bm25 = hybrid_index_engine.rebuild_sparse_index(db)
            logger.info(
                f"[VIDYA Seeder] Indexed {ingested_new} seed documents ({total_bm25} total chunks in Qdrant + BM25)."
            )
        else:
            # Ensure local BM25 index is synchronized with relational DB on ephemeral cloud restarts
            hybrid_index_engine._ensure_sparse_loaded(db)
