"""
Module 7 — Dharma Action Endpoints:
Connects Tri Hita Karana learning with real-world practical implementation & reflection.
Governance Rule: Activity participation records are personal educational reflections and
MUST NEVER be equated with religious devotion scores or spiritual worth.
"""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import DharmaActivity, DharmaLog, User
from app.db.session import get_db
from app.schemas.api_schemas import DharmaLogCreateRequest

router = APIRouter(prefix="/dharma-action", tags=["Dharma Action"])


@router.get("/activities")
def list_dharma_activities(
    pillar: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    q = db.query(DharmaActivity)
    if pillar and pillar in ("parahyangan", "pawongan", "palemahan"):
        q = q.filter(DharmaActivity.pillar == pillar)
    activities = q.order_by(DharmaActivity.created_at.asc()).all()

    user_logs = (
        db.query(DharmaLog)
        .filter(DharmaLog.user_id == current_user.id)
        .all()
    )
    count_by_act: Dict[str, int] = {}
    for lg in user_logs:
        count_by_act[lg.activity_id] = count_by_act.get(lg.activity_id, 0) + 1

    return {
        "governance_notice": (
            "Jurnal Dharma Action berfungsi sebagai ruang refleksi pembelajaran kontekstual (Svadhyaya). "
            "Catatan partisipasi bukan merupakan skor pahala, tingkat kesalehan, atau ukuran nilai spiritual seseorang."
        ),
        "activities": [
            {
                "id": a.id,
                "pillar": a.pillar,
                "category": a.category,
                "title": a.title,
                "description": a.description,
                "philosophical_basis": a.philosophical_basis,
                "practical_steps": a.practical_steps_json or [],
                "reflection_prompt": a.reflection_prompt,
                "estimated_duration": a.estimated_duration,
                "user_reflection_count": count_by_act.get(a.id, 0),
            }
            for a in activities
        ],
    }


@router.post("/logs", status_code=status.HTTP_201_CREATED)
def record_dharma_action_log(
    payload: DharmaLogCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    act = db.query(DharmaActivity).filter(DharmaActivity.id == payload.activity_id).first()
    if not act:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kegiatan Dharma Action tidak ditemukan.",
        )

    log = DharmaLog(
        user_id=current_user.id,
        activity_id=act.id,
        action_date=payload.action_date.strip(),
        location_context=payload.location_context.strip() if payload.location_context else None,
        personal_reflection=payload.personal_reflection.strip(),
        documentation_notes=(
            payload.documentation_notes.strip() if payload.documentation_notes else None
        ),
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    return {
        "id": log.id,
        "activity_id": act.id,
        "activity_title": act.title,
        "pillar": act.pillar,
        "action_date": log.action_date,
        "location_context": log.location_context,
        "personal_reflection": log.personal_reflection,
        "documentation_notes": log.documentation_notes,
        "created_at": log.created_at,
    }


@router.get("/logs/me")
def get_my_dharma_logs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    rows = (
        db.query(DharmaLog, DharmaActivity)
        .join(DharmaActivity, DharmaLog.activity_id == DharmaActivity.id)
        .filter(DharmaLog.user_id == current_user.id)
        .order_by(DharmaLog.created_at.desc())
        .all()
    )

    pillar_summary = {"parahyangan": 0, "pawongan": 0, "palemahan": 0}
    logs_out: List[Dict[str, Any]] = []
    for log, act in rows:
        if act.pillar in pillar_summary:
            pillar_summary[act.pillar] += 1
        logs_out.append(
            {
                "id": log.id,
                "activity_id": act.id,
                "activity_title": act.title,
                "category": act.category,
                "pillar": act.pillar,
                "action_date": log.action_date,
                "location_context": log.location_context,
                "personal_reflection": log.personal_reflection,
                "documentation_notes": log.documentation_notes,
                "created_at": log.created_at,
            }
        )

    return {
        "total_reflections": len(logs_out),
        "pillar_distribution": pillar_summary,
        "logs": logs_out,
    }
