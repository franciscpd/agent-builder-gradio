# Optimized Dockerfile - Reduced from 8GB to ~1.5GB
# Changes: Using OpenAI API for embeddings (no PyTorch/sentence-transformers)

FROM python:3.11-slim AS builder

WORKDIR /app

# Install minimal build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Install Poetry
ENV POETRY_VERSION=1.7.1
ENV POETRY_HOME=/opt/poetry
ENV POETRY_NO_INTERACTION=1
ENV POETRY_VIRTUALENVS_IN_PROJECT=1
ENV POETRY_VIRTUALENVS_CREATE=1
ENV POETRY_CACHE_DIR=/tmp/poetry_cache

RUN curl -sSL https://install.python-poetry.org | python3 - && \
    cd /usr/local/bin && \
    ln -s /opt/poetry/bin/poetry && \
    poetry --version

# Copy dependency files
COPY pyproject.toml poetry.lock* ./

# Install dependencies (no heavy ML packages!)
RUN poetry install --without dev --no-root && \
    # Clean up cache aggressively
    rm -rf $POETRY_CACHE_DIR ~/.cache/pip && \
    find /app/.venv -type f -name "*.pyc" -delete && \
    find /app/.venv -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

# Final stage - ultra slim
FROM python:3.11-slim

WORKDIR /app

# Install only runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copy virtual environment from builder
ENV VIRTUAL_ENV=/app/.venv
COPY --from=builder ${VIRTUAL_ENV} ${VIRTUAL_ENV}
ENV PATH="${VIRTUAL_ENV}/bin:$PATH"

# Copy application code (only necessary files)
COPY app ./app
COPY alembic ./alembic
COPY alembic.ini ./
COPY run_gradio.py run_api.py ./
COPY scripts ./scripts
COPY docker/entrypoint.sh /entrypoint.sh

# Create necessary directories and set permissions
RUN mkdir -p alembic/versions && \
    chmod +x /entrypoint.sh

# Install postgresql-client for pg_isready (health checks)
RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Expose ports
EXPOSE 7860 8000

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app
ENV APP_MODE=gradio

# Health check (checks based on APP_MODE)
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:${GRADIO_PORT:-7860} || curl -f http://localhost:${API_PORT:-8000}/health || exit 1

# Use entrypoint for flexible startup
ENTRYPOINT ["/entrypoint.sh"]
