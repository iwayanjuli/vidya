---
title: VIDYA Backend — Advanced RAG Tri Hita Karana
emoji: 🌿
colorFrom: green
colorTo: yellow
sdk: gradio
sdk_version: 5.23.1
python_version: "3.12"
app_file: app.py
pinned: false
---

# VIDYA Backend API & 12-Stage Advanced RAG Engine (Gradio + FastAPI)

Backend terpadu **VIDYA (Virtual Hindu Learning Platform)** yang berjalan di atas **Hugging Face Spaces Gradio SDK (Free Tier 16 GB RAM)** sekaligus melayani seluruh endpoint REST & SSE FastAPI untuk Frontend **Nuxt 3 (Vercel)**:

- **REST & SSE API Prefix**: `/api/v1`
- **OpenAPI Swagger UI**: `/docs`
- **Healthcheck**: `/health`
- **Dense Retrieval**: `sentence-transformers/all-MiniLM-L6-v2` (~90 MB, 384-dim CPU ringan) + Qdrant Cloud
- **Sparse Retrieval**: `BM25` (`bm25s` + `PySastrawi`)
- **Cross-Encoder Reranking**: `cross-encoder/ms-marco-MiniLM-L-6-v2` (~90 MB)
- **Database**: PostgreSQL (Neon / Supabase)
