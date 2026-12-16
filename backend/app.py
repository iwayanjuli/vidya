"""
VIDYA — Hugging Face Spaces (Gradio SDK Free Tier) + FastAPI Combined Entrypoint.

Why this works 100% FREE on Hugging Face Spaces without Docker:
1. Hugging Face Gradio SDK executes `python app.py` on port 7860.
2. All VIDYA FastAPI REST & SSE endpoints (`/api/v1/*`, `/docs`, `/health`) remain 100% active
   and serve the Nuxt 3 Frontend hosted on Vercel.
3. A lightweight Gradio Status & RAG Diagnostic UI is mounted at `/` via `gr.mount_gradio_app`,
   satisfying Hugging Face Spaces' Gradio healthcheck and allowing instant live RAG testing.
"""

import inspect
import json
import logging
import os

# Hard-override GRADIO_SSR_MODE="false" and force GRADIO_SERVER_PORT="7860"
# BEFORE importing gradio, because HF Spaces Gradio 5 base images pre-set
# GRADIO_SSR_MODE="true" and GRADIO_SERVER_PORT="7861" (expecting a Node SSR proxy on 7860).
TARGET_PORT = int(os.environ.get("PORT", "7860"))
os.environ["GRADIO_SSR_MODE"] = "false"
os.environ["GRADIO_SERVER_PORT"] = str(TARGET_PORT)
os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("USE_TORCH", "1")

import uvicorn

from app.core.config import settings
from app.db.models import Document, DocumentChunk
from app.db.session import SessionLocal
from app.main import app as fastapi_app
from app.services.ingestion.indexer import get_or_create_rag_config, hybrid_index_engine
from app.services.rag.llm_provider import llm_provider_service
from app.services.rag.pipeline import run_advanced_rag_pipeline
from migrations.migrate import run_migrations

logger = logging.getLogger("vidya.gradio_entry")

# Compatibility guard if user's Hugging Face Space temporarily has ZeroGPU hardware selected:
# registering a lightweight @spaces.GPU probe prevents HF's ZeroGPU supervisor from
# aborting startup with "No @spaces.GPU function detected during startup", while all
# actual VIDYA inference runs 100% on lightweight CPU (~180 MB total models).
try:
    import spaces  # type: ignore

    @spaces.GPU
    def _hf_zerogpu_compat_probe() -> str:
        return "vidya-cpu-mode"
except Exception:
    pass


def _get_system_status_markdown() -> str:
    try:
        with SessionLocal() as db:
            doc_count = db.query(Document).filter(Document.indexing_status == "indexed").count()
            chunk_count = db.query(DocumentChunk).count()
            cfg = get_or_create_rag_config(db)
            llm_mode = llm_provider_service.resolve_active_provider(cfg.llm_provider)
        idx_stats = hybrid_index_engine.get_index_stats()
        db_kind = "SQLite (Local)" if settings.DATABASE_URL.startswith("sqlite") else "PostgreSQL (Cloud)"
        qdrant_kind = "Qdrant Cloud" if settings.QDRANT_URL else "Qdrant Embedded Disk"
        return (
            f"### Status Layanan VIDYA Backend: **ONLINE**\n"
            f"- **REST & SSE API Base (untuk Vercel Nuxt 3)**: `/api/v1` | **Swagger Docs**: `/docs` | **Health**: `/health`\n"
            f"- **Database Relasional**: `{db_kind}` | **Vector Store**: `{qdrant_kind}` (`{idx_stats['dense_vectors_count']}` vektor `{idx_stats['embedding_model']}`)\n"
            f"- **Dokumen Terindeks**: `{doc_count}` dokumen (`{chunk_count}` segmen semantik) | **Mode LLM Aktif**: `{llm_mode}`"
        )
    except Exception as exc:
        return f"### Status Layanan VIDYA Backend: **INITIALIZING**\nDetail: `{exc}`"


async def _gradio_test_rag(query: str, knowledge_level: str):
    if not query or not query.strip():
        return "Silakan masukkan pertanyaan terlebih dahulu.", "{}"
    with SessionLocal() as db:
        result = await run_advanced_rag_pipeline(
            db,
            query=query.strip(),
            knowledge_level=knowledge_level,
        )
        meta_summary = {
            "detected_pillar": result.detected_pillar,
            "detected_topic": result.detected_topic,
            "detected_intent": result.detected_intent,
            "abstained": result.abstained,
            "citations_count": len(result.citations),
            "citations": [
                f"[{c['ref_id']}] {c['title']} (Hal. {c['page_number']}, Skor: {c['relevance_score']})"
                for c in result.citations
            ],
            "rag_trace": result.rag_trace,
        }
        return result.answer_markdown, json.dumps(meta_summary, indent=2, ensure_ascii=False)


def build_combined_asgi_app():
    try:
        import gradio as gr
    except ImportError as exc:
        raise RuntimeError(
            "Paket 'gradio' belum terinstal. Jalankan `pip install gradio` untuk mode Gradio SDK, "
            "atau jalankan `uvicorn app.main:app --port 8000` untuk mode FastAPI murni."
        ) from exc

    with gr.Blocks(title="VIDYA — Advanced RAG Backend & API Gateway") as demo:
        gr.Markdown(
            "# 🌿 VIDYA — Virtual Hindu Learning Platform (Backend & Advanced RAG Gateway)\n"
            "*Empowering Tri Hita Karana Through Intelligent Education.*"
        )
        status_md = gr.Markdown(_get_system_status_markdown)
        refresh_btn = gr.Button("🔄 Perbarui Status Telemetri", size="sm")
        refresh_btn.click(fn=_get_system_status_markdown, outputs=status_md)

        gr.Markdown("---\n### Uji Cepat 12-Stage Advanced RAG Pipeline")
        with gr.Row():
            q_input = gr.Textbox(
                label="Pertanyaan Uji (Bahasa Indonesia)",
                placeholder="Contoh: Bagaimana sistem Subak di Bali mengimplementasikan ketiga pilar Tri Hita Karana?",
                lines=2,
                scale=4,
            )
            lvl_input = gr.Dropdown(
                choices=["beginner", "intermediate", "advanced"],
                value="intermediate",
                label="Tingkat Pengetahuan",
                scale=1,
            )
        ask_btn = gr.Button("Jalankan Hybrid Retrieval (Multilingual MiniLM + BM25 + Cross-Encoder)", variant="primary")

        with gr.Row():
            ans_out = gr.Markdown(label="Jawaban Terstruktur VIDYA")
        trace_out = gr.Code(label="Sitasi & Telemetri Pipeline RAG (JSON)", language="json")

        ask_btn.click(
            fn=_gradio_test_rag,
            inputs=[q_input, lvl_input],
            outputs=[ans_out, trace_out],
        )

    # Explicitly disable Gradio 5 SSR on the Blocks instance and mount_gradio_app
    if hasattr(demo, "ssr_mode"):
        demo.ssr_mode = False

    mount_kwargs = {}
    if "ssr_mode" in inspect.signature(gr.mount_gradio_app).parameters:
        mount_kwargs["ssr_mode"] = False

    # Mount Gradio UI at `/` AFTER all `/api/v1/*`, `/docs`, and `/health` routes on `fastapi_app`
    return gr.mount_gradio_app(fastapi_app, demo, path="/", **mount_kwargs)


if __name__ == "__main__":
    host = os.environ.get("GRADIO_SERVER_NAME", "0.0.0.0")
    run_migrations()
    combined_app = build_combined_asgi_app()
    logger.info(f"Starting VIDYA FastAPI + Gradio Gateway on {host}:{TARGET_PORT} (SSR disabled)")
    uvicorn.run(combined_app, host=host, port=TARGET_PORT)
