"""
Module 4 — Case-Based Learning Endpoints:
Workflow:
1. Display case scenario
2. User analyzes situation & identifies relevant Tri Hita Karana pillar
3. User submits answer
4. Generate RAG-grounded AI feedback, philosophical principles explanation,
   recommended solutions, and verified learning references
"""

import re
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import enforce_rate_limit
from app.db.models import CaseStudy, CaseSubmission, User
from app.db.session import get_db
from app.schemas.api_schemas import CaseSubmissionRequest
from app.services.rag.pipeline import run_advanced_rag_pipeline

router = APIRouter(prefix="/cases", tags=["Case-Based Learning"])


@router.get("")
def list_case_studies(
    pillar: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    q = db.query(CaseStudy)
    if pillar and pillar in ("parahyangan", "pawongan", "palemahan"):
        q = q.filter(CaseStudy.pillar == pillar)
    cases = q.order_by(CaseStudy.created_at.asc()).all()

    completed_case_ids = {
        cs.case_id
        for cs in db.query(CaseSubmission)
        .filter(CaseSubmission.user_id == current_user.id)
        .all()
    }

    return [
        {
            "id": c.id,
            "slug": c.slug,
            "pillar": c.pillar,
            "title": c.title,
            "category": c.category,
            "difficulty": c.difficulty,
            "context_location": c.context_location,
            "scenario_preview": c.scenario_text[:220] + "...",
            "is_completed": c.id in completed_case_ids,
        }
        for c in cases
    ]


@router.get("/{slug}")
def get_case_study_detail(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    case = db.query(CaseStudy).filter(CaseStudy.slug == slug).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Studi kasus tidak ditemukan.",
        )

    past_subs = (
        db.query(CaseSubmission)
        .filter(
            CaseSubmission.case_id == case.id,
            CaseSubmission.user_id == current_user.id,
        )
        .order_by(CaseSubmission.created_at.desc())
        .limit(5)
        .all()
    )

    return {
        "id": case.id,
        "slug": case.slug,
        "title": case.title,
        "category": case.category,
        "difficulty": case.difficulty,
        "context_location": case.context_location,
        "scenario_text": case.scenario_text,
        "analysis_prompts": case.analysis_prompts_json or [],
        "past_submissions": [
            {
                "id": s.id,
                "selected_pillar": s.selected_pillar,
                "pillar_is_correct": s.pillar_is_correct,
                "user_analysis": s.user_analysis,
                "proposed_solution": s.proposed_solution,
                "ai_feedback_summary": s.ai_feedback_summary,
                "philosophical_explanation": s.philosophical_explanation,
                "recommended_solutions": s.recommended_solutions_json or [],
                "references": s.references_json or [],
                "comprehension_score": s.comprehension_score,
                "created_at": s.created_at,
            }
            for s in past_subs
        ],
    }


@router.post("/{case_id}/submit")
async def submit_case_analysis(
    case_id: str,
    payload: CaseSubmissionRequest,
    _: None = Depends(enforce_rate_limit),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    case = db.query(CaseStudy).filter(CaseStudy.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Studi kasus tidak ditemukan.",
        )

    pillar_is_correct = payload.selected_pillar == case.pillar

    # Query the real Advanced RAG pipeline for authoritative philosophical references on this case
    rag_query = (
        f"Prinsip filosofis Hindu dan solusi Tri Hita Karana ({case.pillar}) untuk kasus: "
        f"{case.title}. Kata kunci: {case.search_query_hint}"
    )
    rag_result = await run_advanced_rag_pipeline(
        db,
        query=rag_query,
        knowledge_level=current_user.knowledge_level or "intermediate",
        pillar_filter=case.pillar,
    )

    # Evaluate conceptual depth of user's analysis & proposed solution transparently
    combined_user_text = f"{payload.user_analysis} {payload.proposed_solution}".lower()
    principle_terms = set(
        w.lower()
        for p in (case.key_principles_json or [])
        for w in re.findall(r"[a-zA-Z]{4,}", p)
        if w.lower() not in {"dalam", "untuk", "dengan", "tidak", "serta", "antara"}
    )
    matched_terms = sum(1 for t in principle_terms if t in combined_user_text)
    concept_coverage = min(1.0, matched_terms / max(4, int(len(principle_terms) * 0.35)))
    length_depth = min(1.0, len(combined_user_text.split()) / 45.0)
    pillar_score = 35.0 if pillar_is_correct else 15.0
    comprehension_score = round(pillar_score + (concept_coverage * 40.0) + (length_depth * 25.0), 1)
    comprehension_score = min(100.0, comprehension_score)

    if pillar_is_correct:
        pillar_feedback = (
            f"Tepat sekali! Anda berhasil mengidentifikasi **{case.pillar.capitalize()}** sebagai pilar fokus utama "
            f"dalam studi kasus *{case.title}*."
        )
    else:
        pillar_feedback = (
            f"Anda memilih pilar **{payload.selected_pillar.capitalize()}**, sedangkan dimensi utama yang paling krusial "
            f"pada skenario ini adalah **{case.pillar.capitalize()}** (meskipun dalam Tri Hita Karana ketiganya saling berkaitan)."
        )

    strength_note = (
        "Analisis dan usulan solusi Anda telah mengaitkan nilai etis/filosofis secara kontekstual dan konstruktif."
        if comprehension_score >= 70
        else "Analisis Anda sudah memberikan langkah awal yang baik; Anda dapat memperkayanya dengan merujuk langsung pada konsep filosofis dan pustaka suci berikut."
    )

    ai_feedback_summary = f"{pillar_feedback}\n\n{strength_note}"

    principles_md = "\n".join(f"- {kp}" for kp in (case.key_principles_json or []))
    philosophical_explanation = (
        f"**Prinsip Kunci Studi Kasus:**\n{principles_md}\n\n"
        f"**Sintesis Sumber Pengetahuan VIDYA:**\n"
        f"{rag_result.structured_sections.get('direct_answer', '')}\n\n"
        f"{rag_result.structured_sections.get('philosophical_perspective', '')}"
    )

    submission = CaseSubmission(
        user_id=current_user.id,
        case_id=case.id,
        selected_pillar=payload.selected_pillar,
        pillar_is_correct=pillar_is_correct,
        user_analysis=payload.user_analysis.strip(),
        proposed_solution=payload.proposed_solution.strip(),
        ai_feedback_summary=ai_feedback_summary,
        philosophical_explanation=philosophical_explanation,
        recommended_solutions_json=case.recommended_actions_json or [],
        references_json=rag_result.citations,
        comprehension_score=comprehension_score,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    return {
        "submission_id": submission.id,
        "expected_pillar": case.pillar,
        "selected_pillar": submission.selected_pillar,
        "pillar_is_correct": submission.pillar_is_correct,
        "comprehension_score": submission.comprehension_score,
        "ai_feedback_summary": submission.ai_feedback_summary,
        "philosophical_explanation": submission.philosophical_explanation,
        "recommended_solutions": submission.recommended_solutions_json,
        "references": submission.references_json,
        "created_at": submission.created_at,
    }
