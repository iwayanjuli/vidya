"""
Module 5 — Interactive & Adaptive Knowledge Assessment Endpoints:
- Multiple-choice, True/False, and Scenario-based questions
- Adaptive question difficulty progression (Easy -> Medium -> Hard)
- Pre-test, Practice, and Post-test stages
- Instant feedback supported by verified knowledge sources & progress visualization
"""

from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import Assessment, AssessmentAttempt, AssessmentQuestion, User
from app.db.session import get_db
from app.schemas.api_schemas import AssessmentSubmitRequest

router = APIRouter(prefix="/assessments", tags=["Knowledge Assessment"])

DIFFICULTY_RANK = {"easy": 1, "medium": 2, "hard": 3}


@router.get("")
def list_assessments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    assessments = (
        db.query(Assessment)
        .filter(Assessment.is_active.is_(True))
        .order_by(Assessment.created_at.asc())
        .all()
    )
    user_attempts = (
        db.query(AssessmentAttempt)
        .filter(AssessmentAttempt.user_id == current_user.id)
        .order_by(AssessmentAttempt.created_at.desc())
        .all()
    )

    attempts_by_ass: Dict[str, List[AssessmentAttempt]] = {}
    for att in user_attempts:
        attempts_by_ass.setdefault(att.assessment_id, []).append(att)

    out: List[Dict[str, Any]] = []
    for a in assessments:
        atts = attempts_by_ass.get(a.id, [])
        best_score = max((x.score_percent for x in atts), default=None)
        out.append(
            {
                "id": a.id,
                "slug": a.slug,
                "title": a.title,
                "description": a.description,
                "pillar": a.pillar,
                "default_stage": a.assessment_stage,
                "duration_minutes": a.duration_minutes,
                "is_adaptive": a.is_adaptive,
                "question_count": len(a.questions),
                "attempts_count": len(atts),
                "best_score_percent": best_score,
                "last_score_percent": atts[0].score_percent if atts else None,
            }
        )
    return out


@router.get("/history/me")
def get_my_assessment_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    rows = (
        db.query(AssessmentAttempt, Assessment)
        .join(Assessment, AssessmentAttempt.assessment_id == Assessment.id)
        .filter(AssessmentAttempt.user_id == current_user.id)
        .order_by(AssessmentAttempt.created_at.desc())
        .all()
    )
    return [
        {
            "id": att.id,
            "assessment_id": ass.id,
            "assessment_slug": ass.slug,
            "assessment_title": ass.title,
            "pillar": ass.pillar,
            "stage": att.assessment_stage,
            "score_percent": att.score_percent,
            "correct_count": att.correct_count,
            "total_questions": att.total_questions,
            "highest_difficulty_reached": att.highest_difficulty_reached,
            "pillar_breakdown": att.pillar_breakdown_json,
            "created_at": att.created_at,
        }
        for att, ass in rows
    ]


@router.get("/{slug}")
def get_assessment_session(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    assessment = db.query(Assessment).filter(Assessment.slug == slug).first()
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Modul asesmen tidak ditemukan.",
        )

    # Order questions by adaptive difficulty ladder (easy -> medium -> hard) then order_index
    ordered_questions = sorted(
        assessment.questions,
        key=lambda q: (DIFFICULTY_RANK.get(q.difficulty, 2), q.order_index),
    )

    has_pretest = (
        db.query(AssessmentAttempt)
        .filter(
            AssessmentAttempt.user_id == current_user.id,
            AssessmentAttempt.assessment_id == assessment.id,
            AssessmentAttempt.assessment_stage == "pretest",
        )
        .first()
        is not None
    )

    return {
        "id": assessment.id,
        "slug": assessment.slug,
        "title": assessment.title,
        "description": assessment.description,
        "pillar": assessment.pillar,
        "duration_minutes": assessment.duration_minutes,
        "is_adaptive": assessment.is_adaptive,
        "recommended_stage": (
            "posttest"
            if (assessment.pillar == "comprehensive" and has_pretest)
            else assessment.assessment_stage
        ),
        "questions": [
            {
                "id": q.id,
                "pillar": q.pillar,
                "question_type": q.question_type,
                "difficulty": q.difficulty,
                "order_index": idx,
                "scenario_context": q.scenario_context,
                "question_text": q.question_text,
                "options": q.options_json,
            }
            for idx, q in enumerate(ordered_questions, start=1)
        ],
    }


@router.post("/{assessment_id}/submit")
def submit_assessment(
    assessment_id: str,
    payload: AssessmentSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asesmen tidak ditemukan.",
        )

    q_map: Dict[str, AssessmentQuestion] = {q.id: q for q in assessment.questions}
    if not q_map:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Asesmen belum memiliki butir pertanyaan.",
        )

    ans_lookup = {a.question_id: a.selected_option_id for a in payload.answers}

    correct_count = 0
    highest_diff = "easy"
    pillar_breakdown: Dict[str, Dict[str, int]] = {
        "parahyangan": {"correct": 0, "total": 0},
        "pawongan": {"correct": 0, "total": 0},
        "palemahan": {"correct": 0, "total": 0},
    }
    answers_detail: List[Dict[str, Any]] = []

    ordered_questions = sorted(
        assessment.questions,
        key=lambda q: (DIFFICULTY_RANK.get(q.difficulty, 2), q.order_index),
    )

    for q in ordered_questions:
        selected = ans_lookup.get(q.id, "")
        is_correct = selected.strip().upper() == q.correct_option_id.strip().upper()
        if q.pillar in pillar_breakdown:
            pillar_breakdown[q.pillar]["total"] += 1
            if is_correct:
                pillar_breakdown[q.pillar]["correct"] += 1

        if is_correct:
            correct_count += 1
            if DIFFICULTY_RANK.get(q.difficulty, 1) > DIFFICULTY_RANK.get(highest_diff, 1):
                highest_diff = q.difficulty

        answers_detail.append(
            {
                "question_id": q.id,
                "question_text": q.question_text,
                "pillar": q.pillar,
                "difficulty": q.difficulty,
                "question_type": q.question_type,
                "selected_option_id": selected,
                "correct_option_id": q.correct_option_id,
                "is_correct": is_correct,
                "explanation": q.explanation,
                "source_reference": q.source_reference,
            }
        )

    total_q = len(ordered_questions)
    score_pct = round((correct_count / total_q) * 100.0, 1)

    attempt = AssessmentAttempt(
        user_id=current_user.id,
        assessment_id=assessment.id,
        assessment_stage=payload.assessment_stage,
        score_percent=score_pct,
        correct_count=correct_count,
        total_questions=total_q,
        highest_difficulty_reached=highest_diff,
        pillar_breakdown_json=pillar_breakdown,
        answers_detail_json=answers_detail,
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    return {
        "attempt_id": attempt.id,
        "assessment_title": assessment.title,
        "stage": attempt.assessment_stage,
        "score_percent": attempt.score_percent,
        "correct_count": attempt.correct_count,
        "total_questions": attempt.total_questions,
        "highest_difficulty_reached": attempt.highest_difficulty_reached,
        "pillar_breakdown": attempt.pillar_breakdown_json,
        "feedback_items": attempt.answers_detail_json,
        "governance_note": (
            "Skor asesmen ini merupakan indikator kemajuan pemahaman konseptual (learning progress), "
            "bukan ukuran tingkat ketaatan atau kesucian spiritual seseorang."
        ),
        "created_at": attempt.created_at,
    }
