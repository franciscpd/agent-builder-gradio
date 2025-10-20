#!/bin/bash
# Entrypoint script for Agent Builder Platform
# Handles initialization, migrations, and application startup

set -e

echo "🤖 Agent Builder Platform - Starting..."
echo ""

# ================================
# 1. Wait for Database
# ================================
echo "⏳ Waiting for database to be ready..."

MAX_RETRIES=30
RETRY_COUNT=0

until pg_isready -h "${DATABASE_HOST:-postgres}" -p "${DATABASE_PORT:-5432}" -U "${DATABASE_USER:-user}" > /dev/null 2>&1; do
    RETRY_COUNT=$((RETRY_COUNT + 1))
    if [ $RETRY_COUNT -ge $MAX_RETRIES ]; then
        echo "❌ Database connection timeout after ${MAX_RETRIES} attempts"
        exit 1
    fi
    echo "   Database not ready yet (attempt $RETRY_COUNT/$MAX_RETRIES)..."
    sleep 2
done

echo "✅ Database is ready!"
echo ""

# ================================
# 2. Run Database Migrations
# ================================
if [ "${SKIP_MIGRATIONS:-false}" != "true" ]; then
    echo "🔄 Running database migrations..."
    alembic upgrade head
    echo "✅ Migrations complete!"
    echo ""
else
    echo "⏭️  Skipping migrations (SKIP_MIGRATIONS=true)"
    echo ""
fi

# ================================
# 3. Seed Templates (First Run Only)
# ================================
if [ "${SEED_TEMPLATES:-true}" = "true" ]; then
    echo "🌱 Seeding templates (if needed)..."
    python scripts/seed_templates.py || echo "   Note: Templates may already exist"
    echo ""
fi

# ================================
# 4. Start Application
# ================================
APP_MODE="${APP_MODE:-gradio}"

echo "▶️  Starting application in ${APP_MODE} mode..."
echo ""

case "$APP_MODE" in
    "api")
        echo "🚀 Starting FastAPI server on port ${API_PORT:-8000}..."
        exec uvicorn app.api.main:app \
            --host "${API_HOST:-0.0.0.0}" \
            --port "${API_PORT:-8000}" \
            ${UVICORN_RELOAD:+--reload}
        ;;
    
    "gradio"|"ui")
        echo "🎨 Starting Gradio UI on port ${GRADIO_PORT:-7860}..."
        exec python -m app.ui.main
        ;;
    
    "both")
        echo "🔀 Starting both Gradio and FastAPI..."
        echo "   This requires a process manager (not recommended for production)"
        # Start API in background
        uvicorn app.api.main:app --host 0.0.0.0 --port 8000 &
        # Start Gradio in foreground
        exec python -m app.ui.main
        ;;
    
    *)
        echo "❌ Unknown APP_MODE: $APP_MODE"
        echo "   Valid options: gradio, api, both"
        exit 1
        ;;
esac

