# Multi-stage Dockerfile for FastAPI Core Service
FROM python:3.12-slim AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY services/api/requirements.txt requirements.txt
RUN pip install --no-cache-dir --user torch torchvision --extra-index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir --user -r requirements.txt

# Install local open-source AI package
COPY packages/handtoyou-detector /build/packages/handtoyou-detector
RUN pip install --no-cache-dir --user /build/packages/handtoyou-detector

# Final Production Stage
FROM python:3.12-slim AS runner

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libpq5 \
    libgl1 \
    libglib2.0-0 \
    libxcb1 \
    libsm6 \
    libxext6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

# Copy installed Python packages from builder
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Copy application source code & local AI models
COPY services/api/src/ /app/services/api/src/
COPY services/api/models/ /app/services/api/models/
COPY services/api/config/ /app/services/api/config/
COPY services/api/alembic/ /app/services/api/alembic/
COPY services/api/alembic.ini /app/services/api/alembic.ini

EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=5s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "services.api.src.main:app", "--host", "0.0.0.0", "--port", "8000"]

