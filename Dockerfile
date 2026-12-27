# ==============================================================================
# ZIM WEB — FASTAPI BACKEND DOCKERFILE (RENDER FREE 512MB COMPATIBLE)
# ==============================================================================

FROM python:3.12-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY services/ai_knowledge/requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Final runtime image
FROM python:3.12-slim AS runner

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy installed python packages from builder
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy backend application source & curated knowledge packs
COPY services/ai_knowledge/ /app/services/ai_knowledge/
COPY knowledge/ /app/knowledge/
COPY scripts/import_curated_chroma.py /app/scripts/import_curated_chroma.py
COPY data/curated_ielts_knowledge_local_384d.jsonl.gz /app/data/curated_ielts_knowledge_local_384d.jsonl.gz
COPY data/course_ielts_55_65_knowledge.jsonl.gz /app/data/course_ielts_55_65_knowledge.jsonl.gz

# Deterministically reconstruct read-only ChromaDB from curated artifact (fails build if missing/empty)
RUN python /app/scripts/import_curated_chroma.py \
      --artifact /app/data/curated_ielts_knowledge_local_384d.jsonl.gz \
      --target /app/data/chroma && \
    rm -f /app/data/curated_ielts_knowledge_local_384d.jsonl.gz

# Create non-root system user for security and pre-warm ONNX embedding cache in writable /app/.cache
ENV HOME=/app/.cache \
    XDG_CACHE_HOME=/app/.cache
RUN mkdir -p /app/.cache/chroma && \
    python -c "from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2; ONNXMiniLM_L6_V2()(['warmup'])" && \
    groupadd -r zimweb && useradd -r -g zimweb zimweb && \
    chown -R zimweb:zimweb /app

USER zimweb

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8000 \
    CHROMA_PERSIST_DIR=/app/data/chroma \
    CHROMA_COLLECTION=zimweb_ielts_knowledge_local

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD sh -c 'curl -f http://localhost:${PORT:-8000}/healthz || exit 1'

# Single worker for Render Free 512MB RAM; binds dynamically to Render's assigned $PORT
CMD ["sh", "-c", "uvicorn services.ai_knowledge.app:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
