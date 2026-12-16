import json
from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_ROOT.parent


class Settings(BaseSettings):
    APP_NAME: str = "VIDYA — Virtual Hindu Learning Platform"
    APP_TAGLINE: str = "Empowering Tri Hita Karana Through Intelligent Education."
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"
    BACKEND_CORS_ORIGINS: str = '["http://localhost:3000","http://127.0.0.1:3000","http://localhost:3001"]'

    # Security
    SECRET_KEY: str = "vidya-thk-secure-jwt-signing-key-2026-parahyangan-pawongan-palemahan"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    RATE_LIMIT_PER_MINUTE: int = 120

    # Database & Cache
    DATABASE_URL: str = f"sqlite:///{(BACKEND_ROOT / 'data' / 'vidya.db').as_posix()}"
    REDIS_URL: Optional[str] = None

    # Vector & Sparse Storage
    QDRANT_URL: Optional[str] = None
    QDRANT_API_KEY: Optional[str] = None
    QDRANT_LOCAL_PATH: str = str(BACKEND_ROOT / "data" / "qdrant")
    QDRANT_COLLECTION: str = "vidya_knowledge_chunks"
    BM25_INDEX_PATH: str = str(BACKEND_ROOT / "data" / "bm25_index")
    UPLOAD_DIR: str = str(BACKEND_ROOT / "uploads")
    MAX_UPLOAD_SIZE_MB: int = 25
    PORT: int = 8000
    CORS_ALLOW_VERCEL_REGEX: bool = True

    # Models (Ultra-Lightweight CPU defaults — ~180 MB combined)
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"
    RERANKER_MODEL_NAME: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    HF_LOCAL_FILES_ONLY: bool = True

    # RAG Defaults
    RAG_TOP_K_DENSE: int = 8
    RAG_TOP_K_SPARSE: int = 8
    RAG_RRF_K: int = 60
    RAG_TOP_K_RERANK: int = 5
    RAG_RELEVANCE_THRESHOLD: float = 0.15
    RAG_CHUNK_SIZE: int = 650
    RAG_CHUNK_OVERLAP: int = 110
    RAG_MAX_RETRY_LOOPS: int = 1

    # LLM Providers
    LLM_PROVIDER: str = "auto"
    LLM_TEMPERATURE: float = 0.2
    LLM_MAX_TOKENS: int = 1600

    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    OPENAI_MODEL: str = "gpt-4o-mini"

    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    ANTHROPIC_API_KEY: Optional[str] = None
    ANTHROPIC_MODEL: str = "claude-3-5-sonnet-latest"

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:7b"

    model_config = SettingsConfigDict(
        env_file=[str(PROJECT_ROOT / ".env"), str(BACKEND_ROOT / ".env")],
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        raw = self.BACKEND_CORS_ORIGINS.strip()
        if raw.startswith("["):
            try:
                return json.loads(raw)
            except Exception:
                pass
        return [o.strip() for o in raw.split(",") if o.strip()]

    @property
    def resolved_database_url(self) -> str:
        url = self.DATABASE_URL.strip()
        if url.startswith("sqlite:///./"):
            rel = url.replace("sqlite:///./", "")
            abs_path = (BACKEND_ROOT / rel).resolve()
            abs_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{abs_path.as_posix()}"
        # Normalize Supabase / Neon PostgreSQL URLs for SQLAlchemy 2.0 + psycopg2
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql+psycopg2://", 1)
        elif url.startswith("postgresql://"):
            url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
        return url

    @property
    def resolved_qdrant_path(self) -> Path:
        p = Path(self.QDRANT_LOCAL_PATH)
        if not p.is_absolute():
            p = (BACKEND_ROOT / p).resolve()
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def resolved_bm25_path(self) -> Path:
        p = Path(self.BM25_INDEX_PATH)
        if not p.is_absolute():
            p = (BACKEND_ROOT / p).resolve()
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def resolved_upload_dir(self) -> Path:
        p = Path(self.UPLOAD_DIR)
        if not p.is_absolute():
            p = (BACKEND_ROOT / p).resolve()
        p.mkdir(parents=True, exist_ok=True)
        return p


def resolve_hf_model_path(model_id: str) -> str:
    """
    Resolve a HuggingFace repo ID (e.g. 'BAAI/bge-m3') directly to its local
    snapshot directory if cached on disk, avoiding unnecessary Hub network roundtrips.
    """
    if not model_id or Path(model_id).is_dir():
        return model_id
    hub_dir = Path.home() / ".cache" / "huggingface" / "hub"
    repo_folder = hub_dir / f"models--{model_id.replace('/', '--')}"
    if repo_folder.is_dir():
        ref_main = repo_folder / "refs" / "main"
        if ref_main.is_file():
            rev = ref_main.read_text(encoding="utf-8").strip()
            snap = repo_folder / "snapshots" / rev
            if snap.is_dir() and (snap / "config.json").is_file():
                return str(snap)
        snapshots_dir = repo_folder / "snapshots"
        if snapshots_dir.is_dir():
            for cand in snapshots_dir.iterdir():
                if cand.is_dir() and (cand / "config.json").is_file():
                    return str(cand)
    return model_id


settings = Settings()
