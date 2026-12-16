"""
Module 1 (Dashboard) & Learning Progress Analytics Endpoints:
- Personalized welcome, Tri Hita Karana 3-pillar visual progress indicators
- Recently accessed materials, recommended learning topics, recent AI Tutor conversations
- Daily Dharma reflection & comprehensive Learning Progress report
"""

from datetime import datetime, timezone
from typing import Any, Dict, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import (
    Assessment,
    AssessmentAttempt,
    CaseStudy,
    CaseSubmission,
    Conversation,
    DailyReflection,
    DharmaActivity,
    DharmaLog,
    Document,
    LearningTopic,
    SavedMaterial,
    User,
    UserTopicProgress,
)
from app.db.session import get_db

router = APIRouter(prefix="/dashboard", tags=["Dashboard & Learning Progress"])


def _compute_pillar_progress(db: Session, user_id: str) -> Dict[str, Any]:
    topics = db.query(LearningTopic).filter(LearningTopic.is_published.is_(True)).all()
    progress_rows = (
        db.query(UserTopicProgress)
        .filter(UserTopicProgress.user_id == user_id)
        .all()
    )
    completed_ids = {p.topic_id for p in progress_rows if p.status == "completed"}

    attempts = (
        db.query(AssessmentAttempt)
        .filter(AssessmentAttempt.user_id == user_id)
        .all()
    )
    case_subs = (
        db.query(CaseSubmission)
        .filter(CaseSubmission.user_id == user_id)
        .all()
    )

    result: Dict[str, Any] = {}
    for pillar in ("parahyangan", "pawongan", "palemahan"):
        p_topics = [t for t in topics if t.pillar == pillar]
        done_count = sum(1 for t in p_topics if t.id in completed_ids)
        total_count = len(p_topics)
        topic_pct = (done_count / total_count * 100.0) if total_count > 0 else 0.0

        # Blend topic completion (70%) + quiz/case mastery (30%) when attempts exist
        p_quiz_scores: List[float] = []
        for att in attempts:
            pb = att.pillar_breakdown_json or {}
            if pillar in pb and pb[pillar].get("total", 0) > 0:
                p_quiz_scores.append((pb[pillar]["correct"] / pb[pillar]["total"]) * 100.0)

        quiz_avg = (sum(p_quiz_scores) / len(p_quiz_scores)) if p_quiz_scores else None
        blended = (
            round(0.7 * topic_pct + 0.3 * quiz_avg, 1)
            if quiz_avg is not None
            else round(topic_pct, 1)
        )

        result[pillar] = {
            "pillar": pillar,
            "completed_topics": done_count,
            "total_topics": total_count,
            "topic_completion_percent": round(topic_pct, 1),
            "assessment_mastery_percent": round(quiz_avg, 1) if quiz_avg is not None else 0.0,
            "cases_analyzed": sum(1 for cs in case_subs if cs.selected_pillar == pillar),
            "progress_percent": min(100.0, blended),
        }

    overall = round(
        sum(result[p]["progress_percent"] for p in ("parahyangan", "pawongan", "palemahan")) / 3.0,
        1,
    )
    return {"pillars": result, "overall_percent": overall, "completed_topic_ids": completed_ids}


@router.get("/overview")
def get_dashboard_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    prog = _compute_pillar_progress(db, current_user.id)
    completed_ids = prog["completed_topic_ids"]

    # Daily Dharma reflection rotated deterministically by day-of-year
    reflections = db.query(DailyReflection).all()
    daily_ref = None
    if reflections:
        day_idx = datetime.now(timezone.utc).timetuple().tm_yday % len(reflections)
        r = reflections[day_idx]
        daily_ref = {
            "pillar": r.pillar,
            "sanskrit_quote": r.sanskrit_quote,
            "translation_id": r.translation_id,
            "source_citation": r.source_citation,
            "reflection_message": r.reflection_message,
            "daily_practice_tip": r.daily_practice_tip,
        }

    # Recently accessed topics
    recent_prog = (
        db.query(UserTopicProgress, LearningTopic)
        .join(LearningTopic, UserTopicProgress.topic_id == LearningTopic.id)
        .filter(UserTopicProgress.user_id == current_user.id)
        .order_by(UserTopicProgress.last_accessed_at.desc())
        .limit(4)
        .all()
    )
    recent_materials = [
        {
            "id": topic.id,
            "slug": topic.slug,
            "title": topic.title,
            "pillar": topic.pillar,
            "status": up.status,
            "last_accessed_at": up.last_accessed_at,
        }
        for up, topic in recent_prog
    ]

    # Recommended topics: prioritize pillar with lowest completion
    pillar_order = sorted(
        ("parahyangan", "pawongan", "palemahan"),
        key=lambda k: prog["pillars"][k]["progress_percent"],
    )
    all_topics = (
        db.query(LearningTopic)
        .filter(LearningTopic.is_published.is_(True))
        .order_by(LearningTopic.order_index)
        .all()
    )
    recommended: List[Dict[str, Any]] = []
    for p_key in pillar_order:
        for t in all_topics:
            if t.pillar == p_key and t.id not in completed_ids:
                recommended.append(
                    {
                        "id": t.id,
                        "slug": t.slug,
                        "title": t.title,
                        "subtitle": t.subtitle,
                        "pillar": t.pillar,
                        "difficulty": t.difficulty,
                        "estimated_minutes": t.estimated_minutes,
                    }
                )
                if len(recommended) >= 3:
                    break
        if len(recommended) >= 3:
            break

    # Recent AI Tutor conversations
    recent_convs = (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.updated_at.desc())
        .limit(4)
        .all()
    )
    conversations_out = [
        {
            "id": c.id,
            "title": c.title,
            "primary_pillar": c.primary_pillar,
            "detected_topic": c.detected_topic,
            "updated_at": c.updated_at,
        }
        for c in recent_convs
    ]

    attempts_count = (
        db.query(AssessmentAttempt)
        .filter(AssessmentAttempt.user_id == current_user.id)
        .count()
    )
    dharma_logs_count = (
        db.query(DharmaLog)
        .filter(DharmaLog.user_id == current_user.id)
        .count()
    )
    library_docs_count = (
        db.query(Document)
        .filter(Document.indexing_status == "indexed")
        .count()
    )

    return {
        "welcome": {
            "full_name": current_user.full_name,
            "knowledge_level": current_user.knowledge_level,
            "role": current_user.role,
            "tagline": "Empowering Tri Hita Karana Through Intelligent Education.",
        },
        "overall_progress_percent": prog["overall_percent"],
        "pillar_progress": prog["pillars"],
        "daily_reflection": daily_ref,
        "recently_accessed": recent_materials,
        "recommended_topics": recommended,
        "recent_conversations": conversations_out,
        "quick_stats": {
            "completed_topics": len(completed_ids),
            "total_topics": len(all_topics),
            "assessments_taken": attempts_count,
            "dharma_reflections": dharma_logs_count,
            "knowledge_documents": library_docs_count,
        },
    }


@router.get("/progress-report")
def get_detailed_learning_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    prog = _compute_pillar_progress(db, current_user.id)

    attempts = (
        db.query(AssessmentAttempt, Assessment)
        .join(Assessment, AssessmentAttempt.assessment_id == Assessment.id)
        .filter(AssessmentAttempt.user_id == current_user.id)
        .order_by(AssessmentAttempt.created_at.asc())
        .all()
    )
    attempt_timeline = [
        {
            "id": att.id,
            "assessment_title": ass.title,
            "pillar": ass.pillar,
            "stage": att.assessment_stage,
            "score_percent": att.score_percent,
            "correct_count": att.correct_count,
            "total_questions": att.total_questions,
            "highest_difficulty": att.highest_difficulty_reached,
            "created_at": att.created_at,
        }
        for att, ass in attempts
    ]

    case_subs = (
        db.query(CaseSubmission, CaseStudy)
        .join(CaseStudy, CaseSubmission.case_id == CaseStudy.id)
        .filter(CaseSubmission.user_id == current_user.id)
        .order_by(CaseSubmission.created_at.desc())
        .all()
    )
    case_history = [
        {
            "id": sub.id,
            "case_title": cs.title,
            "pillar": cs.pillar,
            "pillar_is_correct": sub.pillar_is_correct,
            "comprehension_score": sub.comprehension_score,
            "created_at": sub.created_at,
        }
        for sub, cs in case_subs
    ]

    dharma_rows = (
        db.query(DharmaLog, DharmaActivity)
        .join(DharmaActivity, DharmaLog.activity_id == DharmaActivity.id)
        .filter(DharmaLog.user_id == current_user.id)
        .order_by(DharmaLog.created_at.desc())
        .limit(10)
        .all()
    )
    dharma_timeline = [
        {
            "id": log.id,
            "activity_title": act.title,
            "pillar": act.pillar,
            "action_date": log.action_date,
            "personal_reflection": log.personal_reflection,
            "created_at": log.created_at,
        }
        for log, act in dharma_rows
    ]

    saved_rows = (
        db.query(SavedMaterial)
        .filter(SavedMaterial.user_id == current_user.id)
        .order_by(SavedMaterial.created_at.desc())
        .all()
    )
    saved_items: List[Dict[str, Any]] = []
    for sm in saved_rows:
        if sm.item_type == "document":
            doc = db.query(Document).filter(Document.id == sm.item_id).first()
            if doc:
                saved_items.append(
                    {
                        "bookmark_id": sm.id,
                        "item_type": "document",
                        "item_id": doc.id,
                        "slug": doc.slug,
                        "title": doc.title,
                        "pillar": doc.primary_pillar,
                        "subtitle": doc.category,
                        "created_at": sm.created_at,
                    }
                )
        elif sm.item_type == "topic":
            top = db.query(LearningTopic).filter(LearningTopic.id == sm.item_id).first()
            if top:
                saved_items.append(
                    {
                        "bookmark_id": sm.id,
                        "item_type": "topic",
                        "item_id": top.id,
                        "slug": top.slug,
                        "title": top.title,
                        "pillar": top.pillar,
                        "subtitle": top.subtitle,
                        "created_at": sm.created_at,
                    }
                )

    return {
        "overall_progress_percent": prog["overall_percent"],
        "pillar_progress": prog["pillars"],
        "assessment_timeline": attempt_timeline,
        "case_history": case_history,
        "dharma_reflections": dharma_timeline,
        "saved_materials": saved_items,
    }
