# Project Structure

Complete file structure for the Agent Builder Platform.

## 📊 Statistics

- **Total Python files**: 61
- **Total directories**: 20+
- **Models**: 8
- **Services**: 20+
- **API Routes**: 2 modules
- **UI Tabs**: 5 components
- **Tests**: 4 files
- **Scripts**: 3 utilities

## 📂 Directory Structure

```
gradiopg/
│
├── 📁 app/                          # Main application package
│   ├── 📁 api/                      # FastAPI REST API
│   │   ├── 📁 routes/               # API endpoints
│   │   │   ├── __init__.py
│   │   │   ├── conversations.py    # Conversation CRUD & messaging
│   │   │   └── agents.py           # Agent CRUD & execution
│   │   ├── 📁 schemas/              # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── conversation.py     # Request/response models
│   │   │   └── agent.py            # Agent schemas
│   │   ├── __init__.py
│   │   ├── deps.py                 # FastAPI dependencies
│   │   └── main.py                 # FastAPI app initialization
│   │
│   ├── 📁 core/                     # Core configuration
│   │   ├── __init__.py
│   │   ├── config.py               # Settings with Pydantic
│   │   └── database.py             # Database setup & sessions
│   │
│   ├── 📁 models/                   # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── agent.py                # Agent configuration model
│   │   ├── workflow.py             # Workflow definition model
│   │   ├── conversation.py         # Conversation & Message models
│   │   ├── knowledge.py            # Knowledge base & chunks with pgvector
│   │   ├── execution.py            # Execution logs
│   │   ├── metric.py               # Performance metrics
│   │   └── template.py             # Pre-configured templates
│   │
│   ├── 📁 services/                 # Business logic
│   │   ├── 📁 llm/                  # LLM providers
│   │   │   ├── __init__.py
│   │   │   ├── provider.py         # Abstract LLM interface
│   │   │   ├── openai_provider.py  # OpenAI (GPT-4, etc.)
│   │   │   ├── anthropic_provider.py  # Claude
│   │   │   ├── gemini_provider.py  # Google Gemini
│   │   │   └── factory.py          # Provider factory
│   │   │
│   │   ├── 📁 agents/               # Agent execution system
│   │   │   ├── 📁 tools/            # Agent tools
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py         # Tool interface
│   │   │   │   ├── rag_tool.py     # Knowledge base search
│   │   │   │   └── metadata_tool.py  # Metadata extraction
│   │   │   ├── __init__.py
│   │   │   ├── agent.py            # Agent executor
│   │   │   ├── conversation_manager.py  # Conversation management
│   │   │   └── tool_manager.py     # Tool registry & execution
│   │   │
│   │   ├── 📁 rag/                  # RAG system
│   │   │   ├── __init__.py
│   │   │   ├── embedding.py        # Embedding service
│   │   │   ├── vector_store.py     # pgvector integration
│   │   │   ├── document_processor.py  # Chunking & preprocessing
│   │   │   └── retriever.py        # Semantic search
│   │   │
│   │   ├── 📁 workflow/             # Workflow engine
│   │   │   ├── __init__.py
│   │   │   ├── engine.py           # Workflow executor
│   │   │   └── nodes.py            # Node executors (agent, condition, loop, etc.)
│   │   │
│   │   ├── 📁 evaluation/           # Metrics & evaluation
│   │   │   ├── __init__.py
│   │   │   ├── metrics_collector.py  # Performance tracking
│   │   │   └── evaluator.py        # Quality assessment
│   │   │
│   │   ├── 📁 mcp/                  # Model Context Protocol
│   │   │   └── __init__.py         # MCP client manager (placeholder)
│   │   │
│   │   └── __init__.py
│   │
│   ├── 📁 ui/                       # Gradio interface
│   │   ├── __init__.py
│   │   ├── main.py                 # Main Gradio app
│   │   ├── chat_tab.py             # Chat interface
│   │   ├── agents_tab.py           # Agent management
│   │   ├── workflows_tab.py        # Visual workflow editor
│   │   └── knowledge_tab.py        # Knowledge base UI
│   │
│   └── __init__.py
│
├── 📁 alembic/                      # Database migrations
│   ├── 📁 versions/                 # Migration files
│   │   └── .gitkeep
│   ├── env.py                      # Alembic environment
│   └── script.py.mako              # Migration template
│
├── 📁 docker/                       # Docker configuration
│
├── 📁 scripts/                      # Utility scripts
│   ├── __init__.py
│   ├── init_db.py                  # Database initialization
│   └── seed_templates.py           # Seed templates
│
├── 📁 tests/                        # Test suite
│   ├── __init__.py
│   ├── conftest.py                 # Pytest configuration
│   ├── test_llm_providers.py       # LLM provider tests
│   └── test_agents.py              # Agent system tests
│
├── 📄 Configuration Files
│   ├── pyproject.toml              # Poetry dependencies
│   ├── alembic.ini                 # Alembic configuration
│   ├── .env.example                # Environment variables template
│   ├── .gitignore                  # Git ignore rules
│   └── Makefile                    # Common commands
│
├── 📄 Docker Files
│   ├── Dockerfile                  # Multi-stage build
│   └── docker-compose.yml          # Services orchestration
│
├── 📄 Entry Points
│   ├── run_gradio.py               # Start Gradio UI
│   ├── run_api.py                  # Start FastAPI
│   └── setup.sh                    # Setup script
│
└── 📄 Documentation
    ├── README.md                   # Main documentation
    ├── QUICKSTART.md               # Quick start guide
    ├── IMPLEMENTATION_SUMMARY.md   # Implementation details
    └── PROJECT_STRUCTURE.md        # This file
```

## 🔑 Key Files

### Core Application

| File | Purpose |
|------|---------|
| `app/core/config.py` | Application settings and configuration |
| `app/core/database.py` | Database connection and session management |
| `app/__init__.py` | Package initialization |

### Database Models

| File | Models |
|------|--------|
| `app/models/agent.py` | Agent configuration |
| `app/models/workflow.py` | Workflow definitions |
| `app/models/conversation.py` | Conversations & messages |
| `app/models/knowledge.py` | Documents & embeddings |
| `app/models/execution.py` | Execution logs |
| `app/models/metric.py` | Performance metrics |
| `app/models/template.py` | Pre-configured templates |

### LLM Services

| File | Provider |
|------|----------|
| `app/services/llm/openai_provider.py` | OpenAI (GPT-4, GPT-4o-mini) |
| `app/services/llm/anthropic_provider.py` | Anthropic (Claude) |
| `app/services/llm/gemini_provider.py` | Google Gemini |
| `app/services/llm/factory.py` | Provider factory |

### Agent System

| File | Purpose |
|------|---------|
| `app/services/agents/agent.py` | Agent execution |
| `app/services/agents/conversation_manager.py` | Conversation persistence |
| `app/services/agents/tool_manager.py` | Tool management |
| `app/services/agents/tools/rag_tool.py` | RAG search tool |
| `app/services/agents/tools/metadata_tool.py` | Metadata extraction |

### RAG System

| File | Purpose |
|------|---------|
| `app/services/rag/embedding.py` | Generate embeddings |
| `app/services/rag/vector_store.py` | pgvector operations |
| `app/services/rag/document_processor.py` | Document chunking |
| `app/services/rag/retriever.py` | Semantic search |

### Workflow Engine

| File | Purpose |
|------|---------|
| `app/services/workflow/engine.py` | Workflow execution |
| `app/services/workflow/nodes.py` | Node executors |

### API Layer

| File | Purpose |
|------|---------|
| `app/api/main.py` | FastAPI app |
| `app/api/routes/conversations.py` | Conversation endpoints |
| `app/api/routes/agents.py` | Agent endpoints |
| `app/api/schemas/conversation.py` | Conversation schemas |
| `app/api/schemas/agent.py` | Agent schemas |

### UI Layer

| File | Purpose |
|------|---------|
| `app/ui/main.py` | Gradio app |
| `app/ui/chat_tab.py` | Chat interface |
| `app/ui/agents_tab.py` | Agent management UI |
| `app/ui/workflows_tab.py` | Workflow editor UI |
| `app/ui/knowledge_tab.py` | Knowledge base UI |

### Scripts & Utilities

| File | Purpose |
|------|---------|
| `scripts/init_db.py` | Initialize database with pgvector |
| `scripts/seed_templates.py` | Seed pre-configured templates |
| `run_gradio.py` | Launch Gradio UI |
| `run_api.py` | Launch FastAPI server |
| `setup.sh` | Automated setup script |

### Configuration

| File | Purpose |
|------|---------|
| `pyproject.toml` | Dependencies and project metadata |
| `alembic.ini` | Database migration configuration |
| `.env.example` | Environment variables template |
| `Makefile` | Common development commands |
| `Dockerfile` | Container image definition |
| `docker-compose.yml` | Multi-container setup |

### Documentation

| File | Purpose |
|------|---------|
| `README.md` | Comprehensive project documentation |
| `QUICKSTART.md` | 5-minute getting started guide |
| `IMPLEMENTATION_SUMMARY.md` | Technical implementation details |
| `PROJECT_STRUCTURE.md` | File structure reference |

## 📦 Python Packages

The project is organized into the following Python packages:

```
app
├── api              # REST API (FastAPI)
├── core             # Core configuration
├── models           # Database models
├── services         # Business logic
│   ├── llm          # LLM providers
│   ├── agents       # Agent system
│   ├── rag          # RAG system
│   ├── workflow     # Workflow engine
│   ├── evaluation   # Metrics
│   └── mcp          # MCP clients
└── ui               # User interface (Gradio)
```

## 🔧 Configuration Files

- **pyproject.toml**: Dependencies, project metadata, tool configs
- **alembic.ini**: Database migration settings
- **.env**: Environment variables (not in repo, copy from .env.example)
- **Makefile**: Convenience commands
- **docker-compose.yml**: Service orchestration
- **Dockerfile**: Application container

## 📝 Notes

- All `__init__.py` files properly set up package structure
- Services are modular and can be used independently
- Tests follow the same structure as the main code
- Scripts are executable and include shebangs
- Docker files support both development and production

---

This structure provides a solid foundation for building and deploying AI agents with multiple LLM providers, RAG capabilities, and flexible workflow execution.

