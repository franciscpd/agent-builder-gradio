# 🤖 Agent Builder Platform

**Multi-LLM Agent Builder with Visual Workflow Editor**

Uma plataforma completa para construir, configurar e deployar agentes de IA com suporte para múltiplos provedores de LLM, editor visual de workflows, capacidades RAG e muito mais.

## 🚀 Quick Start

```bash
# Setup completo
./setup.sh

# Ou use Make
make install
make run-ui
```

Acesse: http://localhost:7860

## 📚 Documentação Completa

Toda a documentação está organizada na pasta [`docs/`](./docs/):

- **[Quick Start Guide](./docs/QUICKSTART.md)** - Comece em 5 minutos
- **[Guia Completo](./docs/README.md)** - Documentação detalhada
- **[Sumário de Implementação](./docs/IMPLEMENTATION_SUMMARY.md)** - Detalhes técnicos
- **[Estrutura do Projeto](./docs/PROJECT_STRUCTURE.md)** - Arquitetura de arquivos
- **[Comandos Úteis](./docs/COMMANDS.md)** - Referência de comandos

## ✨ Características

- 🤖 **Multi-LLM**: OpenAI (GPT-4, GPT-4o-mini), Anthropic (Claude), Google (Gemini)
- 🔀 **Editor Visual**: Interface drag-and-drop para workflows complexos
- 📚 **RAG Integrado**: PostgreSQL + pgvector para busca semântica
- 🎨 **Dual Interface**: Gradio UI + FastAPI REST API
- 🐳 **Docker Ready**: Deploy completo com um comando
- 🧪 **Extensível**: Fácil adicionar novos LLMs, tools ou node types

## 🛠️ Tech Stack

- **Python 3.13+**
- **Gradio** (UI) + **FastAPI** (API)
- **PostgreSQL + pgvector** (Database)
- **SQLAlchemy** (ORM)
- **LangChain** (LLM orchestration)
- **Docker** (Deployment)

## 📖 Início Rápido

### Opção 1: Script de Setup (Recomendado)

```bash
./setup.sh
```

### Opção 2: Docker Compose

```bash
cp .env.example .env
# Edite .env com suas API keys
docker-compose up -d
```

### Opção 3: Make Commands

```bash
make install      # Instalar dependências
make migrate      # Rodar migrações
make seed         # Popular templates
make run-ui       # Iniciar Gradio UI
```

## 🔗 Links Úteis

- **Gradio UI**: http://localhost:7860
- **FastAPI**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 📝 License

[Adicione sua licença aqui]

## 🤝 Contribuições

Contribuições são bem-vindas! Veja a [documentação completa](./docs/README.md) para mais detalhes.

---

**Feito com ❤️ usando Python e IA**

