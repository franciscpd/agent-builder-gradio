#!/bin/bash
# Setup script for Agent Builder Platform

set -e

echo "🚀 Setting up Agent Builder Platform..."

# Check if Python 3.13 is available
if ! command -v python3.13 &> /dev/null; then
    echo "⚠️  Python 3.13 not found. Trying python3..."
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python 3 is required but not installed."
        exit 1
    fi
    PYTHON_CMD=python3
else
    PYTHON_CMD=python3.13
fi

echo "✓ Using $PYTHON_CMD"

# Install Poetry if not installed
if ! command -v poetry &> /dev/null; then
    echo "📦 Installing Poetry..."
    curl -sSL https://install.python-poetry.org | $PYTHON_CMD -
    export PATH="$HOME/.local/bin:$PATH"
fi

echo "✓ Poetry is installed"

# Install dependencies
echo "📦 Installing dependencies..."
poetry install

# Copy .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your API keys!"
else
    echo "✓ .env file exists"
fi

# Check if Docker is running
if command -v docker &> /dev/null && docker info > /dev/null 2>&1; then
    echo "✓ Docker is running"
    
    # Ask if user wants to start database with Docker
    read -p "Start PostgreSQL with Docker? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🐳 Starting PostgreSQL container..."
        docker run -d \
            --name agentbuilder-postgres \
            -e POSTGRES_DB=agentbuilder \
            -e POSTGRES_USER=user \
            -e POSTGRES_PASSWORD=pass \
            -p 5432:5432 \
            pgvector/pgvector:pg16 || echo "Container might already exist"
        
        echo "⏳ Waiting for database to be ready..."
        sleep 5
    fi
else
    echo "⚠️  Docker not available. Please install PostgreSQL manually."
fi

# Initialize database
echo "🗄️  Initializing database..."
poetry run python scripts/init_db.py || echo "Note: Database initialization may fail if not connected"

# Run migrations
echo "🔄 Running database migrations..."
poetry run alembic upgrade head || echo "Note: Migrations may fail if database is not ready"

# Seed templates
echo "🌱 Seeding templates..."
poetry run python scripts/seed_templates.py || echo "Note: Seeding may fail if database is not ready"

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env file and add your API keys (OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY)"
echo "  2. Start the Gradio UI: make run-ui (or python run_gradio.py)"
echo "  3. Start the FastAPI: make run-api (or python run_api.py)"
echo "  4. Or use Docker: docker-compose up -d"
echo ""
echo "📚 Documentation: ./docs/QUICKSTART.md or http://localhost:7860 (Gradio)"

