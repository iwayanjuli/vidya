"""
Module 8 — Administrator Dashboard & RAG Governance / Evaluation Endpoints:
- System performance, indexing & embedding telemetry
- User & RBAC management
- Document Upload (PDF / DOCX / TXT), 10-stage Ingestion, Re-indexing, Synchronized Deletion
- Religious Knowledge Governance & Expert Verification workflow
- Live Hybrid Retrieval & Reranking Tester
- RAG Configuration Management
- Privacy-respecting Conversation Monitoring (anonymized & opt-in only)
- Educational Content & Assessment Management
- RAGAS-aligned Technical & Educational Evaluation Runner
"""

from datetime import datetime, timezone
import hashlib
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
import psutil
from sqlalchemy.orm import Session

from app.api.deps import require_admin, require_reviewer_or_admin
from app.core.config import settings
from app.db.models import (
    Assessment,
    AssessmentQuestion,
    Conversation,
    Document,
    DocumentChunk,
    LearningTopic,
    RAGEvaluationRun,
    User,
)
from app.db.session import get_db
from app.schemas.api_schemas import (
    AssessmentQuestionCreateRequest,
    DocumentVerificationUpdate,
    RAGConfigUpdateRequest,
    RetrievalTestRequest,
    TopicCreateRequest,
    UserRoleUpdateRequest,
)
from app.services.ingestion.indexer import (
    delete_document_synchronized,
    get_or_create_rag_config,
    hybrid_index_engine,
    ingest_document_bytes,
    reindex_existing_document,
    slugify,
)
from app.services.rag.evaluator import (
    compute_educational_evaluation_metrics,
    execute_rag_benchmark_evaluation,
)
from app.services.rag.hybrid_retriever import execute_hybrid_retrieval
from app.services.rag.llm_provider import llm_provider_service
from app.services.rag.query_understanding import analyze_and_expand_query

router = APIRouter(prefix="/admin", tags=["Administrator & RAG Governance"])


@router.get("/overview")
def get_admin_overview(
    _: User = Depends(require_reviewer_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    docs = db.query(Document).all()
    total_chunks = db.query(DocumentChunk).count()
    cfg = get_or_create_rag_config(db)
    idx_stats = hybrid_index_engine.get_index_stats()

    mem = psutil.virtual_memory()
    return {
        "counts": {
            "users_total": db.query(User).count(),
            "documents_total": len(docs),
            "documents_indexed": sum(1 for d in docs if d.indexing_status == "indexed"),
            "documents_failed": sum(1 for d in docs if d.indexing_status == "failed"),
            "documents_verified": sum(
                1 for d in docs if d.verification_status in ("verified", "expert_reviewed")
            ),
            "documents_pending_review": sum(
                1 for d in docs if d.verification_status == "pending"
            ),
            "chunks_total": total_chunks,
            "conversations_total": db.query(Conversation).count(),
            "learning_topics_total": db.query(LearningTopic).count(),
            "assessments_total": db.query(Assessment).count(),
        },
        "index_telemetry": idx_stats,
        "active_llm_mode": llm_provider_service.resolve_active_provider(cfg.llm_provider),
        "system_health": {
            "cpu_percent": psutil.cpu_percent(interval=None),
            "memory_used_percent": mem.percent,
            "memory_available_gb": round(mem.available / (1024**3), 2),
            "database_backend": "sqlite" if settings.DATABASE_URL.startswith("sqlite") else "postgresql",
        },
    }


# --- User Management ---
@router.get("/users")
def list_all_users(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    users = db.query(User).order_by(User.created_at.desc()).all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role,
            "knowledge_level": u.knowledge_level,
            "institution": u.institution,
            "is_active": u.is_active,
            "created_at": u.created_at,
        }
        for u in users
    ]


@router.patch("/users/{user_id}")
def update_user_role_status(
    user_id: str,
    payload: UserRoleUpdateRequest,
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pengguna tidak ditemukan.")
    if target.id == current_admin.id and not payload.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Anda tidak dapat menonaktifkan akun Administrator Anda sendiri.",
        )
    target.role = payload.role
    target.is_active = payload.is_active
    db.commit()
    return {"message": "Peran dan status pengguna diperbarui.", "id": target.id, "role": target.role}


# --- Document & Knowledge Base Ingestion Management ---
@router.get("/documents")
def list_admin_documents(
    _: User = Depends(require_reviewer_or_admin),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    docs = db.query(Document).order_by(Document.created_at.desc()).all()
    return [
        {
            "id": d.id,
            "slug": d.slug,
            "title": d.title,
            "filename": d.filename,
            "file_type": d.file_type,
            "file_size": d.file_size,
            "category": d.category,
            "primary_pillar": d.primary_pillar,
            "source_type": d.source_type,
            "is_local_customary": d.is_local_customary,
            "author": d.author,
            "publisher": d.publisher,
            "publication_year": d.publication_year,
            "verification_status": d.verification_status,
            "verified_by": d.verified_by,
            "provenance_notes": d.provenance_notes,
            "indexing_status": d.indexing_status,
            "indexing_progress": d.indexing_progress,
            "page_count": d.page_count,
            "chunk_count": d.chunk_count,
            "error_message": d.error_message,
            "created_at": d.created_at,
        }
        for d in docs
    ]


@router.post("/documents/upload", status_code=status.HTTP_201_CREATED)
async def upload_and_ingest_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    category: str = Form("Tri Hita Karana literature"),
    primary_pillar: str = Form("auto"),
    source_type: str = Form("academic_interpretation"),
    is_local_customary: bool = Form(False),
    author: Optional[str] = Form(None),
    publisher: Optional[str] = Form(None),
    publication_year: Optional[int] = Form(None),
    summary: Optional[str] = Form(None),
    provenance_notes: Optional[str] = Form(None),
    verification_status: str = Form("verified"),
    current_user: User = Depends(require_reviewer_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    filename = file.filename or "uploaded_document.txt"
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ("pdf", "docx", "txt"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Format berkas tidak didukung. Unggah berkas PDF, DOCX, atau TXT.",
        )

    raw_bytes = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(raw_bytes) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Berkas kosong.")
    if len(raw_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Ukuran berkas melebihi batas maksimum {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )

    try:
        doc = ingest_document_bytes(
            db,
            file_bytes=raw_bytes,
            filename=filename,
            title=title,
            category=category if category != "auto" else None,
            primary_pillar=primary_pillar,
            source_type=source_type,
            is_local_customary=is_local_customary,
            author=author,
            publisher=publisher,
            publication_year=publication_year,
            summary=summary,
            provenance_notes=provenance_notes,
            verification_status=verification_status,
            verified_by=current_user.full_name if verification_status in ("verified", "expert_reviewed") else None,
            uploaded_by=current_user.id,
            save_to_disk=True,
            rebuild_bm25=True,
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))

    return {
        "message": "Dokumen berhasil diekstraksi, dipotong secara semantik, dan diindeks ke Qdrant & BM25.",
        "document": {
            "id": doc.id,
            "slug": doc.slug,
            "title": doc.title,
            "category": doc.category,
            "primary_pillar": doc.primary_pillar,
            "page_count": doc.page_count,
            "chunk_count": doc.chunk_count,
            "indexing_status": doc.indexing_status,
            "verification_status": doc.verification_status,
        },
    }


@router.post("/documents/{doc_id}/reindex")
def reindex_document_endpoint(
    doc_id: str,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dokumen tidak ditemukan.")
    updated = reindex_existing_document(db, doc)
    return {
        "message": "Pengindeksan ulang dokumen selesai.",
        "id": updated.id,
        "chunk_count": updated.chunk_count,
        "indexing_status": updated.indexing_status,
    }


@router.patch("/documents/{doc_id}/verify")
def verify_document_governance(
    doc_id: str,
    payload: DocumentVerificationUpdate,
    reviewer: User = Depends(require_reviewer_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dokumen tidak ditemukan.")

    doc.verification_status = payload.verification_status
    if payload.provenance_notes is not None:
        doc.provenance_notes = payload.provenance_notes
    if payload.is_local_customary is not None:
        doc.is_local_customary = payload.is_local_customary
    if payload.source_type is not None:
        doc.source_type = payload.source_type

    if payload.verification_status in ("verified", "expert_reviewed"):
        doc.verified_by = reviewer.full_name
        doc.verified_at = datetime.now(timezone.utc)

    db.commit()
    # Re-sync Qdrant payloads so strict_verified_only filtering reflects updated governance status
    reindex_existing_document(db, doc)
    return {
        "message": "Status verifikasi dan tata kelola sumber berhasil diperbarui.",
        "id": doc.id,
        "verification_status": doc.verification_status,
        "verified_by": doc.verified_by,
    }


@router.delete("/documents/{doc_id}")
def delete_document_endpoint(
    doc_id: str,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dokumen tidak ditemukan.")
    title = doc.title
    delete_document_synchronized(db, doc)
    return {"message": f"Dokumen '{title}' berhasil dihapus dan indeks Qdrant + BM25 telah disinkronisasi."}


# --- RAG Configuration & Retrieval Testing ---
@router.get("/rag/config")
def get_rag_configuration(
    _: User = Depends(require_reviewer_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    cfg = get_or_create_rag_config(db)
    return {
        "embedding_model": cfg.embedding_model,
        "reranker_model": cfg.reranker_model,
        "top_k_dense": cfg.top_k_dense,
        "top_k_sparse": cfg.top_k_sparse,
        "rrf_k": cfg.rrf_k,
        "top_k_rerank": cfg.top_k_rerank,
        "relevance_threshold": cfg.relevance_threshold,
        "chunk_size": cfg.chunk_size,
        "chunk_overlap": cfg.chunk_overlap,
        "max_retry_loops": cfg.max_retry_loops,
        "llm_provider": cfg.llm_provider,
        "llm_model": cfg.llm_model,
        "temperature": cfg.temperature,
        "enable_query_expansion": cfg.enable_query_expansion,
        "enable_reranking": cfg.enable_reranking,
        "enable_contextual_compression": cfg.enable_contextual_compression,
        "enable_answer_validation": cfg.enable_answer_validation,
        "strict_verified_only": cfg.strict_verified_only,
        "resolved_active_provider": llm_provider_service.resolve_active_provider(cfg.llm_provider),
    }


@router.patch("/rag/config")
def update_rag_configuration(
    payload: RAGConfigUpdateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    cfg = get_or_create_rag_config(db)
    update_data = payload.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(cfg, k, v)
    db.commit()
    db.refresh(cfg)
    return {"message": "Konfigurasi Advanced RAG berhasil diperbarui.", "updated_fields": list(update_data.keys())}


@router.post("/rag/test-retrieval")
def test_hybrid_retrieval_endpoint(
    payload: RetrievalTestRequest,
    _: User = Depends(require_reviewer_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    cfg = get_or_create_rag_config(db)
    analysis = analyze_and_expand_query(
        query=payload.query,
        enable_expansion=cfg.enable_query_expansion,
        pillar_override=payload.pillar_filter,
    )
    passages, diag = execute_hybrid_retrieval(
        db,
        resolved_query=analysis.resolved_query,
        dense_query=analysis.dense_search_query,
        sparse_query=analysis.sparse_search_query,
        pillar_filter=payload.pillar_filter,
        top_k_dense=cfg.top_k_dense,
        top_k_sparse=cfg.top_k_sparse,
        rrf_k=cfg.rrf_k,
        top_k_rerank=payload.top_k,
        relevance_threshold=0.0,  # Show all top-k scores in admin diagnostic tester
        enable_reranking=cfg.enable_reranking,
        enable_compression=cfg.enable_contextual_compression,
        strict_verified_only=cfg.strict_verified_only,
        reranker_model=cfg.reranker_model,
    )
    return {
        "query_analysis": {
            "original_query": analysis.original_query,
            "resolved_query": analysis.resolved_query,
            "intent": analysis.intent,
            "topic": analysis.topic,
            "pillar": analysis.pillar,
            "entities": analysis.entities,
            "expanded_terms": analysis.expanded_terms,
        },
        "diagnostics": diag,
        "results": [
            {
                "chunk_id": p.chunk_id,
                "title": p.title,
                "category": p.category,
                "pillar": p.pillar,
                "source_type": p.source_type,
                "verification_status": p.verification_status,
                "page_number": p.page_number,
                "section_title": p.section_title,
                "dense_score": p.dense_score,
                "dense_rank": p.dense_rank,
                "sparse_score": p.sparse_score,
                "sparse_rank": p.sparse_rank,
                "rrf_score": p.rrf_score,
                "rerank_score": p.rerank_score,
                "passes_threshold": p.rerank_score >= cfg.relevance_threshold,
                "compressed_content": p.compressed_content,
            }
            for p in passages
        ],
    }


# --- Privacy-Controlled Conversation Monitoring ---
@router.get("/conversations")
def monitor_conversations_privacy_safe(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Only displays anonymized telemetry for conversations where the learner opted in
    (allow_monitoring == True). User identities are hashed to protect learner privacy.
    """
    opted_out_count = db.query(Conversation).filter(Conversation.allow_monitoring.is_(False)).count()
    convs = (
        db.query(Conversation)
        .filter(Conversation.allow_monitoring.is_(True))
        .order_by(Conversation.updated_at.desc())
        .limit(30)
        .all()
    )

    items: List[Dict[str, Any]] = []
    for c in convs:
        anon_hash = hashlib.sha256(c.user_id.encode("utf-8")).hexdigest()[:10].upper()
        assistant_msgs = [m for m in c.messages if m.role == "assistant"]
        last_trace = assistant_msgs[-1].rag_trace_json if assistant_msgs else None
        items.append(
            {
                "id": c.id,
                "anonymized_learner_id": f"LRN-{anon_hash}",
                "topic_summary": c.title,
                "primary_pillar": c.primary_pillar,
                "detected_topic": c.detected_topic,
                "knowledge_level": c.knowledge_level,
                "turn_count": len(c.messages),
                "last_latency_ms": (last_trace or {}).get("latency_ms"),
                "last_provider_mode": (last_trace or {}).get("provider_mode"),
                "updated_at": c.updated_at,
            }
        )

    return {
        "privacy_policy": "Identitas pribadi pengguna disamarkan secara kriptografis. Sesi dengan opsi privasi non-monitoring dikecualikan secara otomatis.",
        "opted_out_excluded_count": opted_out_count,
        "conversations": items,
    }


# --- Educational Content & Assessment Management ---
@router.post("/content/topics", status_code=status.HTTP_201_CREATED)
def create_learning_topic(
    payload: TopicCreateRequest,
    _: User = Depends(require_reviewer_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    slug = slugify(payload.title)
    if db.query(LearningTopic).filter(LearningTopic.slug == slug).first():
        slug = f"{slug}-{int(datetime.now(timezone.utc).timestamp())}"

    count_in_pillar = db.query(LearningTopic).filter(LearningTopic.pillar == payload.pillar).count()
    topic = LearningTopic(
        pillar=payload.pillar,
        slug=slug,
        title=payload.title,
        subtitle=payload.subtitle,
        difficulty=payload.difficulty,
        order_index=count_in_pillar + 1,
        estimated_minutes=payload.estimated_minutes,
        introduction=payload.introduction,
        concept_explanation=payload.concept_explanation,
        philosophical_references_json=payload.philosophical_references,
        real_life_examples_json=payload.real_life_examples,
        interactive_activity_json=payload.interactive_activity,
        related_tutor_questions_json=payload.related_tutor_questions,
        is_published=True,
    )
    db.add(topic)
    db.commit()
    db.refresh(topic)
    return {"message": "Topik pembelajaran baru berhasil ditambahkan.", "id": topic.id, "slug": topic.slug}


@router.post("/content/questions", status_code=status.HTTP_201_CREATED)
def create_assessment_question(
    payload: AssessmentQuestionCreateRequest,
    _: User = Depends(require_reviewer_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    ass = db.query(Assessment).filter(Assessment.id == payload.assessment_id).first()
    if not ass:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asesmen tidak ditemukan.")

    q = AssessmentQuestion(
        assessment_id=ass.id,
        pillar=payload.pillar,
        question_type=payload.question_type,
        difficulty=payload.difficulty,
        order_index=len(ass.questions) + 1,
        question_text=payload.question_text,
        scenario_context=payload.scenario_context,
        options_json=payload.options,
        correct_option_id=payload.correct_option_id,
        explanation=payload.explanation,
        source_reference=payload.source_reference,
    )
    db.add(q)
    db.commit()
    db.refresh(q)
    return {"message": "Butir soal asesmen berhasil ditambahkan.", "id": q.id}


# --- RAG & Educational Evaluation Dashboard ---
@router.post("/evaluation/run")
async def trigger_rag_evaluation(
    run_name: str = "Evaluasi Terjadwal Advanced RAG",
    current_user: User = Depends(require_reviewer_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    eval_run = await execute_rag_benchmark_evaluation(
        db,
        run_name=run_name,
        triggered_by=current_user.id,
    )
    return {
        "id": eval_run.id,
        "run_name": eval_run.run_name,
        "sample_count": eval_run.sample_count,
        "metrics": {
            "faithfulness": eval_run.faithfulness,
            "answer_relevancy": eval_run.answer_relevancy,
            "context_precision": eval_run.context_precision,
            "context_recall": eval_run.context_recall,
            "retrieval_recall_at_k": eval_run.retrieval_recall_at_k,
            "citation_accuracy": eval_run.citation_accuracy,
            "average_latency_ms": eval_run.average_latency_ms,
        },
        "details": eval_run.details_json,
        "created_at": eval_run.created_at,
    }


@router.get("/evaluation/dashboard")
def get_evaluation_dashboard(
    _: User = Depends(require_reviewer_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    runs = (
        db.query(RAGEvaluationRun)
        .order_by(RAGEvaluationRun.created_at.desc())
        .limit(12)
        .all()
    )
    educational = compute_educational_evaluation_metrics(db)

    return {
        "latest_rag_run": (
            {
                "id": runs[0].id,
                "run_name": runs[0].run_name,
                "sample_count": runs[0].sample_count,
                "faithfulness": runs[0].faithfulness,
                "answer_relevancy": runs[0].answer_relevancy,
                "context_precision": runs[0].context_precision,
                "context_recall": runs[0].context_recall,
                "retrieval_recall_at_k": runs[0].retrieval_recall_at_k,
                "citation_accuracy": runs[0].citation_accuracy,
                "average_latency_ms": runs[0].average_latency_ms,
                "config_snapshot": runs[0].config_snapshot_json,
                "details": runs[0].details_json,
                "created_at": runs[0].created_at,
            }
            if runs
            else None
        ),
        "historical_runs": [
            {
                "id": r.id,
                "run_name": r.run_name,
                "faithfulness": r.faithfulness,
                "answer_relevancy": r.answer_relevancy,
                "context_precision": r.context_precision,
                "context_recall": r.context_recall,
                "retrieval_recall_at_k": r.retrieval_recall_at_k,
                "citation_accuracy": r.citation_accuracy,
                "average_latency_ms": r.average_latency_ms,
                "created_at": r.created_at,
            }
            for r in reversed(runs)
        ],
        "educational_metrics": educational,
    }
