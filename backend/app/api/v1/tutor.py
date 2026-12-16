"""
Module 2 — VIDYA AI Tutor Endpoints (REST + Server-Sent Events Streaming):
- Conversational memory, follow-up coreference resolution, level adaptation
- Automatic topic & Tri Hita Karana pillar identification
- Structured 6-section response + source citations + document references
- Regenerate response, conversation history, and suggested questions
"""

from datetime import datetime, timezone
import json
from typing import Any, AsyncGenerator, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import enforce_rate_limit
from app.db.models import Conversation, ConversationMessage, User
from app.db.session import get_db
from app.schemas.api_schemas import (
    CitationOut,
    RegenerateRequest,
    StructuredSectionsOut,
    TutorAnswerOut,
    TutorQueryRequest,
)
from app.services.rag.generator_validator import build_suggested_questions
from app.services.rag.llm_provider import llm_provider_service
from app.services.rag.pipeline import RAGPipelineOutput, run_advanced_rag_pipeline

router = APIRouter(prefix="/tutor", tags=["VIDYA AI Tutor"])


def _load_or_create_conversation(
    db: Session,
    user: User,
    conversation_id: Optional[str],
    initial_query: str,
    knowledge_level: str,
    allow_monitoring: bool,
) -> Conversation:
    if conversation_id:
        conv = (
            db.query(Conversation)
            .filter(Conversation.id == conversation_id, Conversation.user_id == user.id)
            .first()
        )
        if not conv:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sesi percakapan tidak ditemukan.",
            )
        return conv

    short_title = initial_query.strip()
    if len(short_title) > 76:
        short_title = short_title[:73].rsplit(" ", 1)[0] + "..."
    conv = Conversation(
        user_id=user.id,
        title=short_title,
        knowledge_level=knowledge_level,
        allow_monitoring=allow_monitoring,
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


def _persist_rag_exchange(
    db: Session,
    conv: Conversation,
    user_query: str,
    rag_out: RAGPipelineOutput,
    append_user_msg: bool = True,
) -> ConversationMessage:
    if append_user_msg:
        u_msg = ConversationMessage(
            conversation_id=conv.id,
            role="user",
            content=user_query,
            pillar=rag_out.detected_pillar,
            topic=rag_out.detected_topic,
        )
        db.add(u_msg)

    a_msg = ConversationMessage(
        conversation_id=conv.id,
        role="assistant",
        content=rag_out.answer_markdown,
        pillar=rag_out.detected_pillar,
        topic=rag_out.detected_topic,
        structured_sections_json=rag_out.structured_sections,
        citations_json=rag_out.citations,
        suggested_questions_json=rag_out.suggested_questions,
        rag_trace_json=rag_out.rag_trace,
    )
    db.add(a_msg)

    conv.primary_pillar = rag_out.detected_pillar
    conv.detected_topic = rag_out.detected_topic
    conv.knowledge_level = rag_out.knowledge_level
    conv.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(a_msg)
    return a_msg


@router.post("/ask", response_model=TutorAnswerOut)
async def ask_vidya_tutor(
    payload: TutorQueryRequest,
    _: None = Depends(enforce_rate_limit),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TutorAnswerOut:
    level = payload.knowledge_level or current_user.knowledge_level or "intermediate"
    allow_mon = payload.allow_monitoring and bool(
        (current_user.preferences_json or {}).get("privacy_share_analytics", True)
    )
    conv = _load_or_create_conversation(
        db=db,
        user=current_user,
        conversation_id=payload.conversation_id,
        initial_query=payload.query,
        knowledge_level=level,
        allow_monitoring=allow_mon,
    )

    history = [
        {"role": m.role, "content": m.content}
        for m in conv.messages[-6:]
    ]

    rag_out = await run_advanced_rag_pipeline(
        db,
        query=payload.query,
        knowledge_level=level,
        recent_history=history,
        pillar_filter=payload.pillar_filter,
    )
    a_msg = _persist_rag_exchange(db, conv, payload.query, rag_out, append_user_msg=True)

    return TutorAnswerOut(
        conversation_id=conv.id,
        message_id=a_msg.id,
        answer_markdown=rag_out.answer_markdown,
        detected_pillar=rag_out.detected_pillar,
        detected_topic=rag_out.detected_topic,
        detected_intent=rag_out.detected_intent,
        knowledge_level=rag_out.knowledge_level,
        abstained=rag_out.abstained,
        structured_sections=StructuredSectionsOut(**rag_out.structured_sections),
        citations=[CitationOut(**c) for c in rag_out.citations],
        suggested_questions=rag_out.suggested_questions,
        rag_trace=rag_out.rag_trace,
    )


@router.post("/stream")
async def stream_vidya_tutor(
    payload: TutorQueryRequest,
    _: None = Depends(enforce_rate_limit),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    """SSE streaming endpoint emitting pipeline stage progress, validated answer tokens, and citations."""
    level = payload.knowledge_level or current_user.knowledge_level or "intermediate"
    allow_mon = payload.allow_monitoring and bool(
        (current_user.preferences_json or {}).get("privacy_share_analytics", True)
    )
    conv = _load_or_create_conversation(
        db=db,
        user=current_user,
        conversation_id=payload.conversation_id,
        initial_query=payload.query,
        knowledge_level=level,
        allow_monitoring=allow_mon,
    )
    history = [{"role": m.role, "content": m.content} for m in conv.messages[-6:]]

    rag_out = await run_advanced_rag_pipeline(
        db,
        query=payload.query,
        knowledge_level=level,
        recent_history=history,
        pillar_filter=payload.pillar_filter,
    )
    a_msg = _persist_rag_exchange(db, conv, payload.query, rag_out, append_user_msg=True)

    async def event_generator() -> AsyncGenerator[str, None]:
        meta_event = {
            "type": "meta",
            "conversation_id": conv.id,
            "message_id": a_msg.id,
            "detected_pillar": rag_out.detected_pillar,
            "detected_topic": rag_out.detected_topic,
            "detected_intent": rag_out.detected_intent,
            "knowledge_level": rag_out.knowledge_level,
            "abstained": rag_out.abstained,
        }
        yield f"data: {json.dumps(meta_event, ensure_ascii=False)}\n\n"

        async for token_chunk in llm_provider_service.stream_tokens(rag_out.answer_markdown, chunk_words=5):
            yield f"data: {json.dumps({'type': 'token', 'delta': token_chunk}, ensure_ascii=False)}\n\n"

        done_event = {
            "type": "done",
            "conversation_id": conv.id,
            "message_id": a_msg.id,
            "answer_markdown": rag_out.answer_markdown,
            "structured_sections": rag_out.structured_sections,
            "citations": rag_out.citations,
            "suggested_questions": rag_out.suggested_questions,
            "rag_trace": rag_out.rag_trace,
        }
        yield f"data: {json.dumps(done_event, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.post("/regenerate", response_model=TutorAnswerOut)
async def regenerate_last_response(
    payload: RegenerateRequest,
    _: None = Depends(enforce_rate_limit),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TutorAnswerOut:
    conv = (
        db.query(Conversation)
        .filter(
            Conversation.id == payload.conversation_id,
            Conversation.user_id == current_user.id,
        )
        .first()
    )
    if not conv or not conv.messages:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Percakapan tidak ditemukan atau belum memiliki pesan.",
        )

    # Remove trailing assistant message if present and re-run on last user question
    msgs = list(conv.messages)
    if msgs[-1].role == "assistant":
        db.delete(msgs[-1])
        db.commit()
        msgs = msgs[:-1]

    user_msgs = [m for m in msgs if m.role == "user"]
    if not user_msgs:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tidak ada pertanyaan pengguna untuk diregenerasi.",
        )

    last_user_query = user_msgs[-1].content
    prior_history = [{"role": m.role, "content": m.content} for m in msgs[:-1][-6:]]
    level = payload.knowledge_level or conv.knowledge_level or current_user.knowledge_level

    rag_out = await run_advanced_rag_pipeline(
        db,
        query=last_user_query,
        knowledge_level=level,
        recent_history=prior_history,
    )
    a_msg = _persist_rag_exchange(db, conv, last_user_query, rag_out, append_user_msg=False)

    return TutorAnswerOut(
        conversation_id=conv.id,
        message_id=a_msg.id,
        answer_markdown=rag_out.answer_markdown,
        detected_pillar=rag_out.detected_pillar,
        detected_topic=rag_out.detected_topic,
        detected_intent=rag_out.detected_intent,
        knowledge_level=rag_out.knowledge_level,
        abstained=rag_out.abstained,
        structured_sections=StructuredSectionsOut(**rag_out.structured_sections),
        citations=[CitationOut(**c) for c in rag_out.citations],
        suggested_questions=rag_out.suggested_questions,
        rag_trace=rag_out.rag_trace,
    )


@router.get("/conversations")
def list_user_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    convs = (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )
    return [
        {
            "id": c.id,
            "title": c.title,
            "primary_pillar": c.primary_pillar,
            "detected_topic": c.detected_topic,
            "knowledge_level": c.knowledge_level,
            "message_count": len(c.messages),
            "created_at": c.created_at,
            "updated_at": c.updated_at,
        }
        for c in convs
    ]


@router.get("/conversations/{conversation_id}")
def get_conversation_detail(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    conv = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id,
        )
        .first()
    )
    if not conv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Percakapan tidak ditemukan.",
        )

    return {
        "id": conv.id,
        "title": conv.title,
        "primary_pillar": conv.primary_pillar,
        "detected_topic": conv.detected_topic,
        "knowledge_level": conv.knowledge_level,
        "created_at": conv.created_at,
        "updated_at": conv.updated_at,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "pillar": m.pillar,
                "topic": m.topic,
                "structured_sections": m.structured_sections_json,
                "citations": m.citations_json or [],
                "suggested_questions": m.suggested_questions_json or [],
                "rag_trace": m.rag_trace_json,
                "created_at": m.created_at,
            }
            for m in conv.messages
        ],
    }


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id,
        )
        .first()
    )
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Percakapan tidak ditemukan.")
    db.delete(conv)
    db.commit()
    return {"message": "Riwayat percakapan berhasil dihapus."}


@router.get("/suggested-questions")
def get_starter_questions(pillar: str = "general") -> Dict[str, Any]:
    return {
        "pillar": pillar,
        "questions": build_suggested_questions(pillar, []),
        "featured_by_pillar": {
            "parahyangan": build_suggested_questions("parahyangan", []),
            "pawongan": build_suggested_questions("pawongan", []),
            "palemahan": build_suggested_questions("palemahan", []),
        },
    }
