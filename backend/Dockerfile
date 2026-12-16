FROM python:3.12-slim

# System dependencies for PyMuPDF, psycopg2, and lxml
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root UID 1000 user (required by Hugging Face Spaces Docker runtime)
RUN useradd -m -u 1000 user

WORKDIR /app

# Install CPU-only PyTorch first to keep image compact & fast on Free CPU Cloud
COPY requirements.txt .
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu torch && \
    pip install --no-cache-dir -r requirements.txt psycopg2-binary redis

# Copy backend source and grant ownership to UID 1000
COPY --chown=user:user . .
RUN mkdir -p /app/data /app/uploads /home/user/.cache/huggingface && \
    chown -R user:user /app /home/user/.cache

USER user

ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    HF_HOME=/home/user/.cache/huggingface \
    HF_LOCAL_FILES_ONLY=false \
    USE_TF=0 \
    TRANSFORMERS_NO_TF=1 \
    USE_TORCH=1 \
    PORT=7860

# Pre-cache lightweight multilingual MiniLM embedding & Cross-Encoder reranker during Docker build
RUN python -c "from sentence_transformers import SentenceTransformer, CrossEncoder; SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'); CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')"

EXPOSE 7860

CMD ["sh", "-c", "python migrations/migrate.py && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
