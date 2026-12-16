"""
Module 3 — Tri Hita Karana Learning Center & Saved Materials Endpoints:
- Interactive educational center divided into Parahyangan, Pawongan, and Palemahan
- Learning introduction, concept explanations, philosophical references, real-life examples,
  interactive learning activities, related AI Tutor questions, and completion tracking
"""

from datetime import datetime, timezone
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import LearningTopic, SavedMaterial, User, UserTopicProgress
from app.db.session import get_db
from app.schemas.api_schemas import SaveMaterialRequest, TopicProgressUpdateRequest

router = APIRouter(prefix="/learning", tags=["Tri Hita Karana Learning"])

PILLAR_META = {
    "parahyangan": {
        "name": "Parahyangan",
        "sanskrit_root": "Hyang (Ketuhanan)",
        "tagline": "Harmoni antara Manusia dan Tuhan Yang Maha Esa",
        "introduction": "Mempelajari Tattwa, Panca Sraddha, Bhakti, pemaknaan filosofis Yadnya, hari suci Hindu, kesucian tempat ibadah, serta tanggung jawab spiritual dalam kehidupan modern.",
    },
    "pawongan": {
        "name": "Pawongan",
        "sanskrit_root": "Wong (Kemanusiaan)",
        "tagline": "Harmoni antara Sesama Manusia",
        "introduction": "Mengamalkan empati universal Tat Twam Asi, prinsip nir-kekerasan Ahimsa, etika Susila & Tri Kaya Parisudha, gotong royong, serta toleransi dalam masyarakat multikultural.",
    },
    "palemahan": {
        "name": "Palemahan",
        "sanskrit_root": "Lemah (Alam & Pertiwi)",
        "tagline": "Harmoni antara Manusia dan Alam Lingkungan",
        "introduction": "Menghayati teologi ekologi Hindu, Bhumi Sukta, kearifan sistem irigasi Subak, nilai konservasi Tumpek Wariga & Sad Kertih, pengelolaan sampah, dan hidup berkelanjutan.",
    },
}


@router.get("/pillars")
def list_learning_pillars(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    topics = (
        db.query(LearningTopic)
        .filter(LearningTopic.is_published.is_(True))
        .order_by(LearningTopic.order_index)
        .all()
    )
    prog_rows = (
        db.query(UserTopicProgress)
        .filter(UserTopicProgress.user_id == current_user.id)
        .all()
    )
    prog_map = {p.topic_id: p for p in prog_rows}

    saved_ids = {
        s.item_id
        for s in db.query(SavedMaterial)
        .filter(SavedMaterial.user_id == current_user.id, SavedMaterial.item_type == "topic")
        .all()
    }

    pillars_out: List[Dict[str, Any]] = []
    for p_key in ("parahyangan", "pawongan", "palemahan"):
        p_topics = [t for t in topics if t.pillar == p_key]
        completed_count = sum(
            1 for t in p_topics if prog_map.get(t.id) and prog_map[t.id].status == "completed"
        )
        pillars_out.append(
            {
                "key": p_key,
                **PILLAR_META[p_key],
                "completed_count": completed_count,
                "total_count": len(p_topics),
                "completion_percent": (
                    round(completed_count / len(p_topics) * 100.0, 1) if p_topics else 0.0
                ),
                "topics": [
                    {
                        "id": t.id,
                        "slug": t.slug,
                        "pillar": t.pillar,
                        "title": t.title,
                        "subtitle": t.subtitle,
                        "difficulty": t.difficulty,
                        "order_index": t.order_index,
                        "estimated_minutes": t.estimated_minutes,
                        "status": prog_map[t.id].status if t.id in prog_map else "not_started",
                        "is_saved": t.id in saved_ids,
                    }
                    for t in p_topics
                ],
            }
        )

    return {"pillars": pillars_out}


@router.get("/topics/{slug}")
def get_learning_topic_detail(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    topic = db.query(LearningTopic).filter(LearningTopic.slug == slug).first()
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Materi pembelajaran tidak ditemukan.",
        )

    prog = (
        db.query(UserTopicProgress)
        .filter(
            UserTopicProgress.user_id == current_user.id,
            UserTopicProgress.topic_id == topic.id,
        )
        .first()
    )
    if not prog:
        prog = UserTopicProgress(
            user_id=current_user.id,
            topic_id=topic.id,
            status="in_progress",
            last_accessed_at=datetime.now(timezone.utc),
        )
        db.add(prog)
        db.commit()
        db.refresh(prog)
    else:
        prog.last_accessed_at = datetime.now(timezone.utc)
        db.commit()

    is_saved = (
        db.query(SavedMaterial)
        .filter(
            SavedMaterial.user_id == current_user.id,
            SavedMaterial.item_type == "topic",
            SavedMaterial.item_id == topic.id,
        )
        .first()
        is not None
    )

    sibling_topics = (
        db.query(LearningTopic)
        .filter(LearningTopic.pillar == topic.pillar, LearningTopic.is_published.is_(True))
        .order_by(LearningTopic.order_index)
        .all()
    )

    return {
        "id": topic.id,
        "slug": topic.slug,
        "pillar": topic.pillar,
        "pillar_info": PILLAR_META.get(topic.pillar, {}),
        "title": topic.title,
        "subtitle": topic.subtitle,
        "difficulty": topic.difficulty,
        "order_index": topic.order_index,
        "estimated_minutes": topic.estimated_minutes,
        "introduction": topic.introduction,
        "concept_explanation": topic.concept_explanation,
        "philosophical_references": topic.philosophical_references_json or [],
        "real_life_examples": topic.real_life_examples_json or [],
        "interactive_activity": topic.interactive_activity_json or {},
        "related_tutor_questions": topic.related_tutor_questions_json or [],
        "progress": {
            "status": prog.status,
            "activity_response": prog.activity_response,
            "activity_completed": prog.activity_completed,
            "completed_at": prog.completed_at,
        },
        "is_saved": is_saved,
        "sibling_topics": [
            {"id": s.id, "slug": s.slug, "title": s.title, "order_index": s.order_index}
            for s in sibling_topics
        ],
    }


@router.post("/topics/{topic_id}/progress")
def update_topic_progress(
    topic_id: str,
    payload: TopicProgressUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    topic = db.query(LearningTopic).filter(LearningTopic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topik tidak ditemukan.")

    prog = (
        db.query(UserTopicProgress)
        .filter(
            UserTopicProgress.user_id == current_user.id,
            UserTopicProgress.topic_id == topic.id,
        )
        .first()
    )
    now = datetime.now(timezone.utc)
    if not prog:
        prog = UserTopicProgress(
            user_id=current_user.id,
            topic_id=topic.id,
            status=payload.status,
            activity_response=payload.activity_response,
            activity_completed=payload.activity_completed,
            last_accessed_at=now,
            completed_at=now if payload.status == "completed" else None,
        )
        db.add(prog)
    else:
        prog.status = payload.status
        if payload.activity_response is not None:
            prog.activity_response = payload.activity_response
        prog.activity_completed = payload.activity_completed
        prog.last_accessed_at = now
        if payload.status == "completed" and not prog.completed_at:
            prog.completed_at = now

    db.commit()
    db.refresh(prog)
    return {
        "message": "Kemajuan belajar berhasil disimpan.",
        "topic_id": topic.id,
        "status": prog.status,
        "activity_completed": prog.activity_completed,
        "completed_at": prog.completed_at,
    }


@router.post("/bookmarks")
def save_bookmark(
    payload: SaveMaterialRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    existing = (
        db.query(SavedMaterial)
        .filter(
            SavedMaterial.user_id == current_user.id,
            SavedMaterial.item_type == payload.item_type,
            SavedMaterial.item_id == payload.item_id,
        )
        .first()
    )
    if existing:
        existing.note = payload.note
        db.commit()
        return {"saved": True, "id": existing.id}

    bm = SavedMaterial(
        user_id=current_user.id,
        item_type=payload.item_type,
        item_id=payload.item_id,
        note=payload.note,
    )
    db.add(bm)
    db.commit()
    db.refresh(bm)
    return {"saved": True, "id": bm.id}


@router.delete("/bookmarks/{item_type}/{item_id}")
def remove_bookmark(
    item_type: str,
    item_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    existing = (
        db.query(SavedMaterial)
        .filter(
            SavedMaterial.user_id == current_user.id,
            SavedMaterial.item_type == item_type,
            SavedMaterial.item_id == item_id,
        )
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
    return {"saved": False}
