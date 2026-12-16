from datetime import datetime
from typing import Annotated, Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field, StringConstraints

ValidatedEmail = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        to_lower=True,
        min_length=5,
        max_length=254,
        pattern=r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$",
    ),
]


PillarType = Literal["parahyangan", "pawongan", "palemahan", "general", "comprehensive"]
KnowledgeLevelType = Literal["beginner", "intermediate", "advanced"]


# --- Auth & User ---
class RegisterRequest(BaseModel):
    email: ValidatedEmail
    full_name: str = Field(..., min_length=2, max_length=180)
    password: str = Field(..., min_length=8, max_length=72)
    knowledge_level: KnowledgeLevelType = "beginner"
    institution: Optional[str] = Field(default=None, max_length=180)


class LoginRequest(BaseModel):
    email: ValidatedEmail
    password: str = Field(..., min_length=1, max_length=72)


class UserProfileOut(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    knowledge_level: str
    bio: Optional[str] = None
    institution: Optional[str] = None
    preferences: Dict[str, Any] = Field(default_factory=dict)
    is_active: bool
    created_at: datetime


class AuthTokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserProfileOut


class UpdateProfileRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=180)
    knowledge_level: Optional[KnowledgeLevelType] = None
    bio: Optional[str] = Field(default=None, max_length=600)
    institution: Optional[str] = Field(default=None, max_length=180)
    preferences: Optional[Dict[str, Any]] = None


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=72)


# --- AI Tutor & RAG ---
class TutorQueryRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=2500)
    conversation_id: Optional[str] = None
    knowledge_level: Optional[KnowledgeLevelType] = None
    pillar_filter: Optional[str] = None
    allow_monitoring: bool = True


class RegenerateRequest(BaseModel):
    conversation_id: str
    knowledge_level: Optional[KnowledgeLevelType] = None


class CitationOut(BaseModel):
    ref_id: str
    document_id: str
    title: str
    author: Optional[str] = None
    category: str
    pillar: str
    source_type: str
    verification_status: str
    is_local_customary: bool = False
    page_number: int = 1
    section_title: Optional[str] = None
    excerpt: str
    relevance_score: float


class StructuredSectionsOut(BaseModel):
    direct_answer: str
    conceptual_explanation: str
    philosophical_perspective: str
    tri_hita_karana_connection: str
    real_life_application: str
    references_summary: str


class TutorAnswerOut(BaseModel):
    conversation_id: str
    message_id: str
    answer_markdown: str
    detected_pillar: str
    detected_topic: str
    detected_intent: str
    knowledge_level: str
    abstained: bool = False
    structured_sections: StructuredSectionsOut
    citations: List[CitationOut]
    suggested_questions: List[str]
    rag_trace: Dict[str, Any]


# --- Tri Hita Karana Learning ---
class TopicProgressUpdateRequest(BaseModel):
    status: Literal["in_progress", "completed"] = "completed"
    activity_response: Optional[str] = Field(default=None, max_length=3000)
    activity_completed: bool = True


class SaveMaterialRequest(BaseModel):
    item_type: Literal["document", "topic"]
    item_id: str
    note: Optional[str] = Field(default=None, max_length=500)


# --- Case-Based Learning ---
class CaseSubmissionRequest(BaseModel):
    selected_pillar: Literal["parahyangan", "pawongan", "palemahan"]
    user_analysis: str = Field(..., min_length=20, max_length=4000)
    proposed_solution: str = Field(..., min_length=15, max_length=4000)


# --- Knowledge Assessment ---
class AnswerSubmissionItem(BaseModel):
    question_id: str
    selected_option_id: str


class AssessmentSubmitRequest(BaseModel):
    assessment_stage: Literal["pretest", "practice", "posttest"] = "practice"
    answers: List[AnswerSubmissionItem]


# --- Dharma Action ---
class DharmaLogCreateRequest(BaseModel):
    activity_id: str
    action_date: str = Field(..., min_length=8, max_length=20)
    location_context: Optional[str] = Field(default=None, max_length=180)
    personal_reflection: str = Field(..., min_length=15, max_length=4000)
    documentation_notes: Optional[str] = Field(default=None, max_length=2000)


# --- Admin & Governance ---
class DocumentVerificationUpdate(BaseModel):
    verification_status: Literal["pending", "verified", "expert_reviewed", "flagged"]
    provenance_notes: Optional[str] = None
    is_local_customary: Optional[bool] = None
    source_type: Optional[
        Literal[
            "primary_scripture",
            "academic_interpretation",
            "traditional_lontar",
            "customary_guideline",
        ]
    ] = None


class RetrievalTestRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000)
    pillar_filter: Optional[str] = None
    top_k: int = Field(default=5, ge=1, le=20)


class RAGConfigUpdateRequest(BaseModel):
    top_k_dense: Optional[int] = Field(default=None, ge=2, le=30)
    top_k_sparse: Optional[int] = Field(default=None, ge=2, le=30)
    rrf_k: Optional[int] = Field(default=None, ge=10, le=120)
    top_k_rerank: Optional[int] = Field(default=None, ge=1, le=15)
    relevance_threshold: Optional[float] = Field(default=None, ge=0.0, le=0.95)
    chunk_size: Optional[int] = Field(default=None, ge=250, le=2000)
    chunk_overlap: Optional[int] = Field(default=None, ge=30, le=400)
    max_retry_loops: Optional[int] = Field(default=None, ge=0, le=3)
    llm_provider: Optional[Literal["auto", "openai", "groq", "anthropic", "ollama", "extractive"]] = None
    llm_model: Optional[str] = None
    temperature: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    enable_query_expansion: Optional[bool] = None
    enable_reranking: Optional[bool] = None
    enable_contextual_compression: Optional[bool] = None
    enable_answer_validation: Optional[bool] = None
    strict_verified_only: Optional[bool] = None


class UserRoleUpdateRequest(BaseModel):
    role: Literal["learner", "educator", "expert_reviewer", "admin"]
    is_active: bool = True


class TopicCreateRequest(BaseModel):
    pillar: Literal["parahyangan", "pawongan", "palemahan"]
    title: str = Field(..., min_length=4, max_length=240)
    subtitle: str = Field(..., min_length=4, max_length=320)
    difficulty: KnowledgeLevelType = "beginner"
    estimated_minutes: int = Field(default=15, ge=5, le=120)
    introduction: str = Field(..., min_length=20)
    concept_explanation: str = Field(..., min_length=30)
    philosophical_references: List[Dict[str, Any]] = Field(default_factory=list)
    real_life_examples: List[Dict[str, Any]] = Field(default_factory=list)
    interactive_activity: Dict[str, Any] = Field(default_factory=dict)
    related_tutor_questions: List[str] = Field(default_factory=list)


class AssessmentQuestionCreateRequest(BaseModel):
    assessment_id: str
    pillar: Literal["parahyangan", "pawongan", "palemahan"]
    question_type: Literal["multiple_choice", "true_false", "scenario"] = "multiple_choice"
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    question_text: str = Field(..., min_length=10)
    scenario_context: Optional[str] = None
    options: List[Dict[str, str]]
    correct_option_id: str
    explanation: str = Field(..., min_length=10)
    source_reference: str = Field(..., min_length=3)
