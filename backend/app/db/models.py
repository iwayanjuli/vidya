from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(180), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    # Roles: learner | educator | expert_reviewer | admin
    role: Mapped[str] = mapped_column(String(32), default="learner", index=True)
    # Knowledge level: beginner | intermediate | advanced
    knowledge_level: Mapped[str] = mapped_column(String(24), default="beginner")
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    institution: Mapped[Optional[str]] = mapped_column(String(180), nullable=True)
    preferences_json: Mapped[Dict[str, Any]] = mapped_column(
        JSON,
        default=lambda: {
            "language": "id",
            "daily_reflection": True,
            "privacy_share_analytics": True,
            "focus_pillar": "balanced",
        },
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    filename: Mapped[str] = mapped_column(String(300), nullable=False)
    file_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    file_type: Mapped[str] = mapped_column(String(16), default="txt")  # pdf | docx | txt
    file_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, default=0)

    # Category: Hindu scriptures | Bhagavad Gita | Upanishads | Hindu philosophy |
    # Tri Hita Karana literature | Balinese cultural knowledge | Traditional wisdom and Lontar |
    # Religious and customary guidelines | Academic journals and research
    category: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    # Pillar: parahyangan | pawongan | palemahan | general
    primary_pillar: Mapped[str] = mapped_column(String(32), index=True, default="general")
    # Governance provenance: primary_scripture | academic_interpretation | traditional_lontar | customary_guideline
    source_type: Mapped[str] = mapped_column(String(48), default="academic_interpretation")
    is_local_customary: Mapped[bool] = mapped_column(Boolean, default=False)

    author: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    publisher: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    publication_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    language: Mapped[str] = mapped_column(String(16), default="id")
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    provenance_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Verification: pending | verified | expert_reviewed | flagged
    verification_status: Mapped[str] = mapped_column(String(32), default="pending", index=True)
    verified_by: Mapped[Optional[str]] = mapped_column(String(180), nullable=True)
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Indexing: queued | processing | indexed | failed
    indexing_status: Mapped[str] = mapped_column(String(32), default="queued", index=True)
    indexing_progress: Mapped[int] = mapped_column(Integer, default=0)
    page_count: Mapped[int] = mapped_column(Integer, default=1)
    chunk_count: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    uploaded_by: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    chunks: Mapped[List["DocumentChunk"]] = relationship(
        "DocumentChunk", back_populates="document", cascade="all, delete-orphan"
    )


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    document_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("documents.id", ondelete="CASCADE"), index=True, nullable=False
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    page_number: Mapped[int] = mapped_column(Integer, default=1)
    section_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    token_count: Mapped[int] = mapped_column(Integer, default=0)
    pillar: Mapped[str] = mapped_column(String(32), index=True, default="general")
    category: Mapped[str] = mapped_column(String(80), index=True)
    source_type: Mapped[str] = mapped_column(String(48), default="academic_interpretation")
    vector_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    metadata_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    document: Mapped["Document"] = relationship("Document", back_populates="chunks")

    __table_args__ = (Index("ix_chunk_doc_idx", "document_id", "chunk_index"),)


class LearningTopic(Base):
    __tablename__ = "learning_topics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    pillar: Mapped[str] = mapped_column(String(32), index=True, nullable=False)  # parahyangan | pawongan | palemahan
    slug: Mapped[str] = mapped_column(String(200), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    subtitle: Mapped[str] = mapped_column(String(320), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(24), default="beginner")
    order_index: Mapped[int] = mapped_column(Integer, default=1)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=15)

    introduction: Mapped[str] = mapped_column(Text, nullable=False)
    concept_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    philosophical_references_json: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    real_life_examples_json: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    interactive_activity_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    related_tutor_questions_json: Mapped[List[str]] = mapped_column(JSON, default=list)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class UserTopicProgress(Base):
    __tablename__ = "user_topic_progress"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    topic_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("learning_topics.id", ondelete="CASCADE"), index=True, nullable=False
    )
    status: Mapped[str] = mapped_column(String(24), default="in_progress")  # in_progress | completed
    activity_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    activity_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    last_accessed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (UniqueConstraint("user_id", "topic_id", name="uq_user_topic"),)


class SavedMaterial(Base):
    __tablename__ = "saved_materials"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    item_type: Mapped[str] = mapped_column(String(24), nullable=False)  # document | topic
    item_id: Mapped[str] = mapped_column(String(36), nullable=False)
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    __table_args__ = (UniqueConstraint("user_id", "item_type", "item_id", name="uq_saved_material"),)


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    primary_pillar: Mapped[str] = mapped_column(String(32), default="general", index=True)
    detected_topic: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    knowledge_level: Mapped[str] = mapped_column(String(24), default="beginner")
    allow_monitoring: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    messages: Mapped[List["ConversationMessage"]] = relationship(
        "ConversationMessage",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="ConversationMessage.created_at",
    )


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    conversation_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("conversations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    role: Mapped[str] = mapped_column(String(16), nullable=False)  # user | assistant
    content: Mapped[str] = mapped_column(Text, nullable=False)
    pillar: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    topic: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    structured_sections_json: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    citations_json: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    suggested_questions_json: Mapped[List[str]] = mapped_column(JSON, default=list)
    rag_trace_json: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    conversation: Mapped["Conversation"] = relationship("Conversation", back_populates="messages")


class CaseStudy(Base):
    __tablename__ = "case_studies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    pillar: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(200), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(24), default="intermediate")
    context_location: Mapped[str] = mapped_column(String(160), default="Masyarakat Kontemporer")
    scenario_text: Mapped[str] = mapped_column(Text, nullable=False)
    analysis_prompts_json: Mapped[List[str]] = mapped_column(JSON, default=list)
    key_principles_json: Mapped[List[str]] = mapped_column(JSON, default=list)
    recommended_actions_json: Mapped[List[str]] = mapped_column(JSON, default=list)
    search_query_hint: Mapped[str] = mapped_column(String(300), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class CaseSubmission(Base):
    __tablename__ = "case_submissions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    case_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("case_studies.id", ondelete="CASCADE"), index=True, nullable=False
    )
    selected_pillar: Mapped[str] = mapped_column(String(32), nullable=False)
    pillar_is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    user_analysis: Mapped[str] = mapped_column(Text, nullable=False)
    proposed_solution: Mapped[str] = mapped_column(Text, nullable=False)

    ai_feedback_summary: Mapped[str] = mapped_column(Text, nullable=False)
    philosophical_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    recommended_solutions_json: Mapped[List[str]] = mapped_column(JSON, default=list)
    references_json: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    comprehension_score: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Assessment(Base):
    __tablename__ = "assessments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    slug: Mapped[str] = mapped_column(String(200), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    # Pillar: parahyangan | pawongan | palemahan | comprehensive
    pillar: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    assessment_stage: Mapped[str] = mapped_column(String(24), default="practice")  # pretest | practice | posttest
    duration_minutes: Mapped[int] = mapped_column(Integer, default=15)
    is_adaptive: Mapped[bool] = mapped_column(Boolean, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    questions: Mapped[List["AssessmentQuestion"]] = relationship(
        "AssessmentQuestion", back_populates="assessment", cascade="all, delete-orphan"
    )


class AssessmentQuestion(Base):
    __tablename__ = "assessment_questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    assessment_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("assessments.id", ondelete="CASCADE"), index=True, nullable=False
    )
    pillar: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    # Type: multiple_choice | true_false | scenario
    question_type: Mapped[str] = mapped_column(String(32), default="multiple_choice")
    # Difficulty: easy | medium | hard
    difficulty: Mapped[str] = mapped_column(String(16), default="medium", index=True)
    order_index: Mapped[int] = mapped_column(Integer, default=1)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    scenario_context: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    options_json: Mapped[List[Dict[str, str]]] = mapped_column(JSON, default=list)
    correct_option_id: Mapped[str] = mapped_column(String(16), nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    source_reference: Mapped[str] = mapped_column(String(300), nullable=False)

    assessment: Mapped["Assessment"] = relationship("Assessment", back_populates="questions")


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    assessment_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("assessments.id", ondelete="CASCADE"), index=True, nullable=False
    )
    assessment_stage: Mapped[str] = mapped_column(String(24), default="practice")
    score_percent: Mapped[float] = mapped_column(Float, nullable=False)
    correct_count: Mapped[int] = mapped_column(Integer, nullable=False)
    total_questions: Mapped[int] = mapped_column(Integer, nullable=False)
    highest_difficulty_reached: Mapped[str] = mapped_column(String(16), default="medium")
    pillar_breakdown_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    answers_detail_json: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class DharmaActivity(Base):
    __tablename__ = "dharma_activities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    pillar: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    philosophical_basis: Mapped[str] = mapped_column(Text, nullable=False)
    practical_steps_json: Mapped[List[str]] = mapped_column(JSON, default=list)
    reflection_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_duration: Mapped[str] = mapped_column(String(64), default="30-60 menit")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class DharmaLog(Base):
    __tablename__ = "dharma_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    activity_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("dharma_activities.id", ondelete="CASCADE"), index=True, nullable=False
    )
    action_date: Mapped[str] = mapped_column(String(20), nullable=False)
    location_context: Mapped[Optional[str]] = mapped_column(String(180), nullable=True)
    personal_reflection: Mapped[str] = mapped_column(Text, nullable=False)
    documentation_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class DailyReflection(Base):
    __tablename__ = "daily_reflections"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    pillar: Mapped[str] = mapped_column(String(32), nullable=False)
    sanskrit_quote: Mapped[str] = mapped_column(Text, nullable=False)
    translation_id: Mapped[str] = mapped_column(Text, nullable=False)
    source_citation: Mapped[str] = mapped_column(String(220), nullable=False)
    reflection_message: Mapped[str] = mapped_column(Text, nullable=False)
    daily_practice_tip: Mapped[str] = mapped_column(Text, nullable=False)


class RAGConfiguration(Base):
    __tablename__ = "rag_configurations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    embedding_model: Mapped[str] = mapped_column(
        String(140), default="sentence-transformers/all-MiniLM-L6-v2"
    )
    reranker_model: Mapped[str] = mapped_column(
        String(140), default="cross-encoder/ms-marco-MiniLM-L-6-v2"
    )
    top_k_dense: Mapped[int] = mapped_column(Integer, default=8)
    top_k_sparse: Mapped[int] = mapped_column(Integer, default=8)
    rrf_k: Mapped[int] = mapped_column(Integer, default=60)
    top_k_rerank: Mapped[int] = mapped_column(Integer, default=5)
    relevance_threshold: Mapped[float] = mapped_column(Float, default=0.15)
    chunk_size: Mapped[int] = mapped_column(Integer, default=650)
    chunk_overlap: Mapped[int] = mapped_column(Integer, default=110)
    max_retry_loops: Mapped[int] = mapped_column(Integer, default=1)
    llm_provider: Mapped[str] = mapped_column(String(32), default="auto")
    llm_model: Mapped[str] = mapped_column(String(120), default="gpt-4o-mini")
    temperature: Mapped[float] = mapped_column(Float, default=0.2)
    enable_query_expansion: Mapped[bool] = mapped_column(Boolean, default=True)
    enable_reranking: Mapped[bool] = mapped_column(Boolean, default=True)
    enable_contextual_compression: Mapped[bool] = mapped_column(Boolean, default=True)
    enable_answer_validation: Mapped[bool] = mapped_column(Boolean, default=True)
    strict_verified_only: Mapped[bool] = mapped_column(Boolean, default=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )


class RAGEvaluationRun(Base):
    __tablename__ = "rag_evaluation_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    run_name: Mapped[str] = mapped_column(String(180), nullable=False)
    sample_count: Mapped[int] = mapped_column(Integer, default=0)
    faithfulness: Mapped[float] = mapped_column(Float, default=0.0)
    answer_relevancy: Mapped[float] = mapped_column(Float, default=0.0)
    context_precision: Mapped[float] = mapped_column(Float, default=0.0)
    context_recall: Mapped[float] = mapped_column(Float, default=0.0)
    retrieval_recall_at_k: Mapped[float] = mapped_column(Float, default=0.0)
    citation_accuracy: Mapped[float] = mapped_column(Float, default=0.0)
    average_latency_ms: Mapped[float] = mapped_column(Float, default=0.0)
    config_snapshot_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    details_json: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    triggered_by: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
