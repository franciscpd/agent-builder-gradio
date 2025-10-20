# Changelog

## [0.2.0] - 2025-10-19

### 🚀 Otimizações Principais

**Docker Image Reduction**: 8.08GB → 819MB (89.9% menor!)

#### 🔄 Changed

**RAG System - Migração para OpenAI Embeddings**:
- Removido `sentence-transformers` e PyTorch (economiza ~6GB)
- Implementado embeddings via OpenAI API
- Dimensões: 384 → 1536 (melhor qualidade)
- Modelo: `text-embedding-3-small`
- Custo: ~$0.02/1M tokens

**HNSW Index**:
- Substituído IVFFLAT por HNSW (mais rápido e preciso)
- Parâmetros otimizados:
  - `m = 24`
  - `ef_construction = 128`
  - `ef_search = 80`

**Docker Entrypoint**:
- Adicionado `docker/entrypoint.sh` para startup unificado
- Variável `APP_MODE` (gradio/api/both)
- Auto migrations e seeding
- Health checks melhorados
- Eliminada duplicação de código

**Configurações**:
- Adicionadas variáveis de embedding (EMBEDDING_PROVIDER, EMBEDDING_MODEL, EMBEDDING_DIMENSIONS)
- Adicionadas variáveis HNSW (PG_HNSW_M, PG_HNSW_EF_CONSTRUCTION, PG_HNSW_EF_SEARCH)
- Variáveis de startup (APP_MODE, SKIP_MIGRATIONS, SEED_TEMPLATES)

#### 📚 Documentation

- Criado `docs/EMBEDDING_MIGRATION.md` - Detalhes da migração
- Criado `docs/DOCKER_DEPLOYMENT.md` - Guia de deploy Docker
- Criado `docs/SETUP_COMPARISON.md` - setup.sh vs make
- Criado `docs/CONFIGURATION.md` - Guia de configuração
- Atualizado `docs/INDEX.md` com novos documentos
- Atualizado `docs/IMPLEMENTATION_SUMMARY.md` com mudanças RAG
- Reorganizada documentação em `/docs/`

#### 🐛 Fixed

- Removido ChromaDB (não estava sendo usado)
- Corrigido `pyproject.toml` para formato Poetry
- Otimizado `.dockerignore`
- Simplificado `docker-compose.yml`

#### ⚡ Performance

- Build time: 5 min → 1 min (5x mais rápido)
- Busca vetorial: HNSW mais eficiente que IVFFLAT
- Embeddings: Batch processing (até 2048 textos/request)

---

## [0.1.0] - 2025-10-19

### 🎉 Initial Release

#### ✅ Implementado

**Core Infrastructure**
- ✅ Estrutura modular do projeto com 61 arquivos Python
- ✅ Sistema de configuração com Pydantic Settings
- ✅ Gerenciamento de banco de dados com SQLAlchemy
- ✅ 8 modelos de banco de dados completos

**LLM Providers**
- ✅ OpenAI (GPT-4, GPT-4o-mini, GPT-5)
- ✅ Anthropic (Claude Sonnet, Opus)
- ✅ Google Gemini (Pro, Flash)
- ✅ Suporte a streaming e function calling

**Agent System**
- ✅ AgentExecutor com loop de tool calling
- ✅ ConversationManager para persistência
- ✅ ToolManager com tools built-in
- ✅ RAG Search Tool
- ✅ Metadata Extraction Tool

**RAG System**
- ✅ EmbeddingService com sentence-transformers
- ✅ VectorStore com PostgreSQL + pgvector
- ✅ DocumentProcessor para chunking
- ✅ RAGRetriever para busca semântica

**Workflow Engine**
- ✅ WorkflowEngine para execução de grafos
- ✅ 7 tipos de nós (Agent, Condition, Loop, RAG, Tool, Input, Output)
- ✅ Suporte a branching condicional
- ✅ Gerenciamento de estado

**REST API (FastAPI)**
- ✅ Endpoints de Conversations (CRUD + messaging)
- ✅ Endpoints de Agents (CRUD + execution)
- ✅ Schemas Pydantic para validação
- ✅ Documentação automática (Swagger/ReDoc)
- ✅ CORS configurado

**UI (Gradio)**
- ✅ Interface com 7 tabs
- ✅ Chat para testar agentes
- ✅ Gerenciamento de agentes
- ✅ Workflows com placeholder para React Flow
- ✅ Knowledge Base com upload de documentos

**Evaluation & Metrics**
- ✅ MetricsCollector para tracking
- ✅ AssertivityEvaluator
- ✅ Persistência de métricas

**Docker & Deployment**
- ✅ Dockerfile multi-stage
- ✅ docker-compose.yml completo
- ✅ PostgreSQL + pgvector
- ✅ Redis (opcional)
- ✅ Health checks

**Templates**
- ✅ 5 templates pré-configurados
- ✅ Script de seeding

**Development Tools**
- ✅ setup.sh - Script interativo
- ✅ Makefile com comandos úteis
- ✅ Alembic para migrations
- ✅ pytest para testes
- ✅ Black, Ruff, mypy configurados

**Documentation**
- ✅ 6 documentos em /docs/
- ✅ README completo
- ✅ Quick Start Guide
- ✅ Implementation Summary
- ✅ Project Structure
- ✅ Commands Reference
- ✅ Setup Comparison

#### 📊 Estatísticas

- 61 arquivos Python
- 20+ diretórios
- 8 models de banco de dados
- 3 LLM providers
- 20+ services
- 2 módulos de API
- 5 componentes UI
- 5 templates
- 8+ testes

### 🔧 Technical Stack

- Python 3.13
- Gradio 4.44+
- FastAPI 0.110+
- PostgreSQL 16+ com pgvector
- SQLAlchemy 2.0+
- LangChain
- Docker & Docker Compose
- Poetry

### 📝 Notes

Este é o release inicial completo do Agent Builder Platform. Todos os componentes core estão implementados e funcionais.

### 🚀 Getting Started

```bash
# Setup
./setup.sh

# Ou com Make
make setup

# Rodar
make run-ui
```

Veja [Quick Start Guide](./docs/QUICKSTART.md) para mais detalhes.

