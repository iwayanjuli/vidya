"""
VIDYA — Virtual Hindu Learning Platform (FastAPI Entrypoint)
"Empowering Tri Hita Karana Through Intelligent Education."
"""

from contextlib import asynccontextmanager
import logging
import os

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import (
    admin,
    assessments,
    auth,
    cases,
    dashboard,
    dharma_action,
    learning,
    library,
    tutor,
)
from app.core.config import settings
from app.db.session import Base, SessionLocal, engine
from app.seed.seeder import seed_initial_data

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("vidya.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    skip_seed = os.environ.get("VIDYA_SKIP_BOOT_SEED", "").lower() == "true"
    if not skip_seed:
        with SessionLocal() as db:
            seed_initial_data(db, index_corpus=True)
    logger.info("VIDYA Backend & Hybrid RAG Knowledge Base ready.")
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Intelligent digital educational ecosystem for Hindu philosophy and Tri Hita Karana "
        "(Parahyangan, Pawongan, Palemahan) powered by 12-stage Advanced RAG."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_origin_regex=(
        r"https://.*\.(vercel\.app|pages\.dev|netlify\.app|hf\.space)"
        if settings.CORS_ALLOW_VERCEL_REGEX
        else None
    ),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_safe_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled error on {request.url.path}: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Terjadi kendala internal pada peladen. Tim teknis telah mencatat log secara aman."
        },
    )


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "tagline": settings.APP_TAGLINE,
        "version": "1.0.0",
    }


app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(dashboard.router, prefix=settings.API_V1_PREFIX)
app.include_router(tutor.router, prefix=settings.API_V1_PREFIX)
app.include_router(learning.router, prefix=settings.API_V1_PREFIX)
app.include_router(cases.router, prefix=settings.API_V1_PREFIX)
app.include_router(assessments.router, prefix=settings.API_V1_PREFIX)
app.include_router(library.router, prefix=settings.API_V1_PREFIX)
app.include_router(dharma_action.router, prefix=settings.API_V1_PREFIX)
app.include_router(admin.router, prefix=settings.API_V1_PREFIX)
