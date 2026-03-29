# ============================================================
# Stage 1: Base — shared dependencies for API and Worker
# ============================================================
FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/

# ============================================================
# Stage 2: API — runs the FastAPI application via Uvicorn
# ============================================================
FROM base AS api

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# ============================================================
# Stage 3: Worker — runs the Celery worker process
# ============================================================
FROM base AS worker

CMD ["celery", "-A", "src.infrastructure.celery.celery_app", "worker", "--loglevel=info", "--concurrency=2"]
