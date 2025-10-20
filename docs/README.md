# 🤖 Agent Builder Platform

**Multi-LLM Agent Builder with Visual Workflow Editor**

A comprehensive platform for building, configuring, and deploying AI agents with support for multiple LLM providers, visual workflow editing, RAG capabilities, and more.

## 🌟 Features

- **Multi-LLM Support**: OpenAI (GPT-4, GPT-4o-mini, GPT-5), Anthropic (Claude), Google (Gemini)
- **Visual Workflow Editor**: Drag-and-drop interface for building complex agent workflows
- **RAG System**: PostgreSQL + pgvector for semantic search and knowledge base
- **Agent Tools**: Built-in tools (RAG search, metadata extraction) + custom tools
- **MCP Client Support**: Model Context Protocol integration
- **REST API**: Complete FastAPI-based API for programmatic access
- **Modern UI**: Gradio-based interface with multiple tabs
- **Evaluation & Metrics**: Track performance, assertivity, token usage, and costs
- **Docker Deployment**: Easy deployment with docker-compose

## 🏗️ Architecture

```
gradiopg/
├── app/
│   ├── core/           # Configuration, database
│   ├── models/         # SQLAlchemy models
│   ├── services/       # Business logic
│   │   ├── llm/        # LLM providers (OpenAI, Anthropic, Gemini)
│   │   ├── agents/     # Agent execution system
│   │   ├── rag/        # RAG system with pgvector
│   │   ├── workflow/   # Workflow engine
│   │   ├── mcp/        # MCP clients
│   │   └── evaluation/ # Metrics and evaluation
│   ├── ui/             # Gradio interface
│   └── api/            # FastAPI REST API
├── alembic/            # Database migrations
├── docker/             # Docker configuration
├── tests/              # Tests
└── pyproject.toml      # Dependencies
```

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- PostgreSQL 16+ with pgvector extension
- Docker & Docker Compose (for containerized deployment)

### Local Development

1. **Clone and setup**:
   ```bash
   git clone <repository-url>
   cd gradio
   ```

2. **Install dependencies**:
   ```bash
   pip install poetry
   poetry install
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

4. **Setup database**:
   ```bash
   # Start PostgreSQL with pgvector
   docker run -d \
     --name postgres-pgvector \
     -e POSTGRES_DB=agentbuilder \
     -e POSTGRES_USER=user \
     -e POSTGRES_PASSWORD=pass \
     -p 5432:5432 \
     pgvector/pgvector:pg16
   
   # Run migrations
   alembic upgrade head
   ```

5. **Run the application**:
   ```bash
   # Start Gradio UI
   python -m app.ui.main
   
   # Or start FastAPI (in another terminal)
   uvicorn app.api.main:app --reload
   ```

### Docker Deployment

1. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

2. **Start all services**:
   ```bash
   docker-compose up -d
   ```

3. **Access the application**:
   - Gradio UI: http://localhost:7860
   - FastAPI: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 📚 Usage

### Creating an Agent

Via Gradio UI:
1. Go to the "Agents" tab
2. Fill in agent configuration (name, LLM provider, prompts, tools)
3. Click "Save Agent"
4. Test the agent in the "Chat" tab

Via API:
```python
import requests

response = requests.post("http://localhost:8000/api/agents", json={
    "name": "My Assistant",
    "description": "A helpful assistant",
    "llm_provider": "openai",
    "llm_model": "gpt-4o-mini",
    "system_prompt": "You are a helpful assistant.",
    "temperature": 0.7,
    "max_tokens": 2000,
    "tools": ["search_knowledge_base"]
})
agent = response.json()
```

### Using RAG (Knowledge Base)

1. **Upload documents** (via UI or API):
   ```python
   files = {"file": open("document.pdf", "rb")}
   data = {"title": "My Document", "source": "document.pdf"}
   response = requests.post(
       "http://localhost:8000/api/knowledge/documents",
       files=files,
       data=data
   )
   ```

2. **Search knowledge base**:
   ```python
   response = requests.post("http://localhost:8000/api/knowledge/search", json={
       "query": "What is the main topic?",
       "top_k": 5
   })
   results = response.json()
   ```

### Creating Workflows

Workflows can be created visually in the "Workflows" tab or programmatically:

```python
workflow = {
    "name": "Customer Support Workflow",
    "nodes": [
        {"id": "input", "type": "input", "params": {}},
        {"id": "rag", "type": "rag", "params": {"query_key": "input"}},
        {"id": "agent", "type": "agent", "params": {"agent_id": "..."}},
        {"id": "output", "type": "output", "params": {}}
    ],
    "edges": [
        {"source": "input", "target": "rag"},
        {"source": "rag", "target": "agent"},
        {"source": "agent", "target": "output"}
    ]
}

response = requests.post("http://localhost:8000/api/workflows", json=workflow)
```

## 🔧 Configuration

Key environment variables:

- `OPENAI_API_KEY`: OpenAI API key
- `ANTHROPIC_API_KEY`: Anthropic API key
- `GOOGLE_API_KEY`: Google AI API key
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string (optional)
- `SECRET_KEY`: Secret key for security

See `.env.example` for all available options.

## 🧪 Testing

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=app

# Run specific test file
poetry run pytest tests/test_agents.py
```

## 📖 API Documentation

Once running, visit:
- Interactive API docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## 🛠️ Development

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Code Quality

```bash
# Format code
black app/

# Lint
ruff check app/

# Type checking
mypy app/
```

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 License

[Add your license here]

## 🙏 Acknowledgments

Built with:
- [Gradio](https://gradio.app/) - UI framework
- [FastAPI](https://fastapi.tiangolo.com/) - API framework
- [LangChain](https://langchain.com/) - LLM orchestration
- [pgvector](https://github.com/pgvector/pgvector) - Vector similarity search
- [SQLAlchemy](https://www.sqlalchemy.org/) - Database ORM

## 📧 Contact

[Your contact information]

---

**Made with ❤️ using Python and AI**

