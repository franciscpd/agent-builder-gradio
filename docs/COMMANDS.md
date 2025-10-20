# Useful Commands

Quick reference for common commands used in the Agent Builder Platform.

## 🚀 Quick Start

```bash
# One-command setup
./setup.sh

# Start with Docker
docker-compose up -d

# Start manually
make run-ui          # Gradio UI
make run-api         # FastAPI
```

## 📦 Installation

```bash
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Install dev dependencies
poetry install --with dev
```

## 🗄️ Database

```bash
# Start PostgreSQL with Docker
docker run -d \
  --name agentbuilder-postgres \
  -e POSTGRES_DB=agentbuilder \
  -e POSTGRES_USER=user \
  -e POSTGRES_PASSWORD=pass \
  -p 5432:5432 \
  pgvector/pgvector:pg16

# Stop database
docker stop agentbuilder-postgres

# Remove database
docker rm agentbuilder-postgres

# Initialize database
python scripts/init_db.py

# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Show migration history
alembic history

# Seed templates
python scripts/seed_templates.py
```

## 🏃 Running

```bash
# Gradio UI
python run_gradio.py
# or
poetry run python run_gradio.py
# or
make run-ui

# FastAPI
python run_api.py
# or
poetry run uvicorn app.api.main:app --reload
# or
make run-api

# Both with Docker
docker-compose up -d
docker-compose logs -f app      # Watch Gradio logs
docker-compose logs -f api      # Watch API logs
```

## 🐳 Docker

```bash
# Build images
docker-compose build

# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f app
docker-compose logs -f postgres

# Restart a service
docker-compose restart app

# Execute command in container
docker-compose exec app bash
docker-compose exec postgres psql -U user -d agentbuilder

# Check status
docker-compose ps
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_agents.py

# Run specific test
pytest tests/test_agents.py::test_create_agent

# Run with verbose output
pytest -v

# Run and stop on first failure
pytest -x

# Using Make
make test
```

## 🔍 Code Quality

```bash
# Format code
black app/ tests/
# or
make format

# Check code style
ruff check app/

# Auto-fix issues
ruff check --fix app/

# Type checking
mypy app/

# All linting
make lint
```

## 🔧 Development

```bash
# Install pre-commit hooks (if configured)
pre-commit install

# Run pre-commit on all files
pre-commit run --all-files

# Update dependencies
poetry update

# Add new dependency
poetry add package-name

# Add dev dependency
poetry add --group dev package-name

# Show dependency tree
poetry show --tree

# Export requirements.txt
poetry export -f requirements.txt --output requirements.txt
```

## 🌐 API Testing

```bash
# Test health endpoint
curl http://localhost:8000/health

# Create conversation
curl -X POST http://localhost:8000/api/conversations \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Conversation"}'

# List conversations
curl http://localhost:8000/api/conversations

# Create agent
curl -X POST http://localhost:8000/api/agents \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Agent",
    "llm_provider": "openai",
    "llm_model": "gpt-4o-mini",
    "system_prompt": "You are helpful.",
    "temperature": 0.7,
    "max_tokens": 2000
  }'

# List agents
curl http://localhost:8000/api/agents
```

## 🧹 Cleanup

```bash
# Clean Python cache
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type f -name "*.pyc" -delete

# Clean all
make clean

# Remove Docker containers and volumes
docker-compose down -v

# Remove Docker images
docker rmi $(docker images -q gradio*)
```

## 📊 Database Management

```bash
# Connect to database
docker-compose exec postgres psql -U user -d agentbuilder

# Backup database
docker-compose exec postgres pg_dump -U user agentbuilder > backup.sql

# Restore database
docker-compose exec -T postgres psql -U user agentbuilder < backup.sql

# List tables
docker-compose exec postgres psql -U user -d agentbuilder -c "\dt"

# Check pgvector extension
docker-compose exec postgres psql -U user -d agentbuilder -c "SELECT * FROM pg_extension WHERE extname='vector';"

# Count records in a table
docker-compose exec postgres psql -U user -d agentbuilder -c "SELECT COUNT(*) FROM agents;"
```

## 🔍 Debugging

```bash
# Check Python version
python --version

# Check Poetry version
poetry --version

# Check installed packages
poetry show

# Check environment variables
poetry run python -c "from app.core.config import settings; print(settings.model_dump())"

# Test database connection
poetry run python -c "from app.core.database import engine; print(engine.url)"

# Test LLM provider
poetry run python -c "from app.services.llm.factory import get_llm_provider; provider = get_llm_provider('openai', 'gpt-4o-mini'); print(provider)"

# Interactive Python shell
poetry run python
# >>> from app.models import Agent
# >>> from app.core.database import SessionLocal
# >>> db = SessionLocal()
# >>> agents = db.query(Agent).all()
# >>> print(agents)
```

## 🎯 Common Workflows

### Create a New Agent via API

```bash
# 1. Create conversation
CONV=$(curl -s -X POST http://localhost:8000/api/conversations \
  -H "Content-Type: application/json" \
  -d '{"title": "Test"}' | jq -r '.id')

# 2. Create agent
AGENT=$(curl -s -X POST http://localhost:8000/api/agents \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Agent",
    "llm_provider": "openai",
    "llm_model": "gpt-4o-mini",
    "system_prompt": "You are helpful.",
    "temperature": 0.7,
    "max_tokens": 2000
  }' | jq -r '.id')

# 3. Execute agent
curl -X POST http://localhost:8000/api/agents/$AGENT/execute \
  -H "Content-Type: application/json" \
  -d "{
    \"conversation_id\": \"$CONV\",
    \"message\": \"Hello!\"
  }" | jq
```

### Reset Everything

```bash
# Stop and remove all containers
docker-compose down -v

# Remove database
docker rm -f agentbuilder-postgres

# Clean Python cache
make clean

# Start fresh
./setup.sh
```

### Update After Code Changes

```bash
# If models changed
alembic revision --autogenerate -m "Updated models"
alembic upgrade head

# If dependencies changed
poetry install

# If Docker
docker-compose build
docker-compose up -d
```

## 📝 Notes

- All commands assume you're in the project root directory
- For Windows, replace `./setup.sh` with `bash setup.sh`
- For Docker commands on Windows, ensure Docker Desktop is running
- Use `poetry shell` to activate the virtual environment
- Add `sudo` before Docker commands if needed on Linux

## 🔗 Quick Links

- Gradio UI: http://localhost:7860
- FastAPI: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Alternative API Docs: http://localhost:8000/redoc

