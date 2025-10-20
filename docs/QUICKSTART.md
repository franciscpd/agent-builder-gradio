# Quick Start Guide

Get up and running with Agent Builder Platform in 5 minutes!

## Prerequisites

- Python 3.13+
- PostgreSQL 16+ with pgvector (or Docker)
- API keys for at least one LLM provider (OpenAI, Anthropic, or Google)

## Option 1: Interactive Setup (Recomendado para Iniciantes)

```bash
# Script interativo que configura tudo
./setup.sh

# Edite .env e adicione suas API keys
nano .env

# Inicie a aplicação
make run-ui
```

**Nota**: O `setup.sh` é interativo e pergunta se quer iniciar o PostgreSQL com Docker. Para setup não-interativo, use `make setup`.

## Option 2: Make Commands (Recomendado para Desenvolvedores)

```bash
# Setup completo (não-interativo)
make setup

# Edite .env e adicione suas API keys
nano .env

# Inicie a aplicação
make run-ui
```

Veja [diferença entre setup.sh e make](./SETUP_COMPARISON.md).

## Option 3: Docker Setup

```bash
# Copy environment file
cp .env.example .env

# Edit .env and add your API keys
nano .env

# Start everything with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f app
```

Access the application:
- **Gradio UI**: http://localhost:7860
- **FastAPI**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Option 4: Manual Setup

### 1. Install Dependencies

```bash
# Install Poetry
pip install poetry

# Install project dependencies
poetry install
```

### 2. Setup Database

```bash
# Using Docker
docker run -d \
  --name agentbuilder-postgres \
  -e POSTGRES_DB=agentbuilder \
  -e POSTGRES_USER=user \
  -e POSTGRES_PASSWORD=pass \
  -p 5432:5432 \
  pgvector/pgvector:pg16

# Or install PostgreSQL + pgvector manually
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your API keys
```

### 4. Initialize Database

```bash
# Enable pgvector extension
poetry run python scripts/init_db.py

# Run migrations
poetry run alembic upgrade head

# Seed templates
poetry run python scripts/seed_templates.py
```

### 5. Run Application

```bash
# Start Gradio UI
poetry run python run_gradio.py

# Or start FastAPI (in another terminal)
poetry run python run_api.py
```

## First Steps

### 1. Create Your First Agent

1. Open http://localhost:7860
2. Go to "Agents" tab
3. Fill in:
   - **Name**: My First Agent
   - **LLM Provider**: openai
   - **Model**: gpt-4o-mini
   - **System Prompt**: "You are a helpful assistant."
4. Click "Save Agent"

### 2. Chat with Your Agent

1. Go to "Chat" tab
2. Select your agent from dropdown
3. Type a message and press "Send"

### 3. Add Knowledge (RAG)

1. Go to "Knowledge Base" tab
2. Upload a text file or PDF
3. Your agent can now search this knowledge base!

### 4. Use the API

```python
import requests

# Create conversation
conv = requests.post("http://localhost:8000/api/conversations", json={
    "title": "Test Conversation",
    "agent_id": "<your-agent-id>"
}).json()

# Send message
response = requests.post(
    f"http://localhost:8000/api/conversations/{conv['id']}/messages",
    json={"role": "user", "content": "Hello!"}
)

# Execute agent
result = requests.post(
    f"http://localhost:8000/api/agents/<agent-id>/execute",
    json={
        "conversation_id": conv['id'],
        "message": "Tell me about AI"
    }
).json()

print(result['response'])
```

## Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# View PostgreSQL logs
docker logs agentbuilder-postgres
```

### Import Errors

```bash
# Reinstall dependencies
poetry install --no-cache

# Check Python version
python --version  # Should be 3.13+
```

### API Key Issues

Make sure your `.env` file has valid API keys:
```
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...
```

## Next Steps

- 📖 Read the [full README](README.md)
- 🔧 Explore the [API documentation](http://localhost:8000/docs)
- 🤖 Create more complex workflows in the "Workflows" tab
- 📚 Build a knowledge base for your agents

## Need Help?

- Check the [README](README.md) for detailed documentation
- Review example templates in the "Templates" tab
- Check logs: `docker-compose logs -f` or `tail -f logs/app.log`

