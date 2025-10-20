# ⚙️ Configuração do Projeto

Este documento explica como funciona o sistema de configuração baseado em variáveis de ambiente.

## 📋 Visão Geral

O projeto usa **Pydantic Settings** para carregar configurações de variáveis de ambiente, permitindo configuração flexível sem alterar código.

## 🔧 Como Funciona

```
.env (seu arquivo local)
    ↓
app/core/config.py (carrega com Pydantic)
    ↓
settings (instância global)
    ↓
Usado em toda aplicação
```

## 📁 Arquivos de Configuração

### `.env.example` (Template)
- ✅ Commitado no git
- ✅ Contém todas as variáveis disponíveis
- ✅ Valores de exemplo
- ✅ Documentação inline

### `.env` (Seus valores)
- ❌ **NÃO** commitado no git (no .gitignore)
- ✅ Suas API keys reais
- ✅ Suas configurações específicas
- ✅ Criado a partir de .env.example

### `app/core/config.py` (Código)
- ✅ Define estrutura das configurações
- ✅ Valida tipos com Pydantic
- ✅ Valores padrão para desenvolvimento
- ✅ Carrega automaticamente do .env

## 🚀 Setup Inicial

```bash
# 1. Copiar template
cp .env.example .env

# 2. Editar com suas credenciais
nano .env

# 3. Adicionar pelo menos uma API key
OPENAI_API_KEY=sk-proj-xxx
```

## 📊 Categorias de Configuração

### 1️⃣ Application Settings
```env
ENV=development              # development, staging, production
DEBUG=true                   # Habilita debug mode
APP_NAME=Agent Builder Platform
```

### 2️⃣ Database Configuration
```env
# Local
DATABASE_URL=postgresql://user:pass@localhost:5432/agentbuilder

# Docker
DATABASE_URL=postgresql://user:pass@postgres:5432/agentbuilder
```

**Formato**: `postgresql://user:password@host:port/database`

### 3️⃣ LLM API Keys (Obrigatório - pelo menos uma)
```env
OPENAI_API_KEY=sk-proj-xxx        # OpenAI (GPT-4, etc)
ANTHROPIC_API_KEY=sk-ant-xxx      # Anthropic (Claude)
GOOGLE_API_KEY=xxx                # Google (Gemini)
```

**Onde conseguir**:
- OpenAI: https://platform.openai.com/api-keys
- Anthropic: https://console.anthropic.com/
- Google: https://makersuite.google.com/app/apikey

### 4️⃣ Redis (Opcional)
```env
REDIS_URL=redis://localhost:6379/0  # Para cache
```

### 5️⃣ API Settings
```env
API_HOST=0.0.0.0      # Host da API
API_PORT=8000         # Porta da API
API_PREFIX=/api       # Prefixo dos endpoints
```

### 6️⃣ Gradio UI Settings
```env
GRADIO_HOST=0.0.0.0   # Host do Gradio
GRADIO_PORT=7860      # Porta do Gradio
GRADIO_SHARE=false    # Criar link público?
```

### 7️⃣ Security
```env
SECRET_KEY=changeme-insecure-key-for-development-only
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7 dias
```

⚠️ **IMPORTANTE**: Mude `SECRET_KEY` em produção!

### 8️⃣ RAG Settings
```env
CHUNK_SIZE=1000         # Tamanho dos chunks de texto
CHUNK_OVERLAP=200       # Overlap entre chunks
TOP_K_RESULTS=5         # Quantos resultados retornar
```

### 🔤 Embedding Settings (OpenAI API)
```env
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSIONS=1536
```

**Modelos Disponíveis**:
- `text-embedding-3-small`: 1536 dims, $0.02/1M tokens (recomendado)
- `text-embedding-3-large`: 3072 dims, $0.13/1M tokens (alta qualidade)

**Por que OpenAI API?**:
- ✅ Reduz imagem Docker de 8GB para 1.5GB
- ✅ Alta qualidade de embeddings
- ✅ Consistente com LLMs via API
- ⚠️ Custo: ~$5-10/mês (uso normal)

### 📊 HNSW Index Configuration
```env
PG_HNSW_M=24
PG_HNSW_EF_CONSTRUCTION=128
PG_HNSW_EF_SEARCH=80
```

**Parâmetros HNSW**:
- `M=24`: Conexões por layer (mais = melhor recall, mais memória)
- `EF_CONSTRUCTION=128`: Qualidade na construção do índice
- `EF_SEARCH=80`: Qualidade nas buscas (runtime)

**O que é HNSW?**:
- Hierarchical Navigable Small World graph
- Mais rápido e preciso que IVFFLAT
- Ideal para < 10M vetores
- Melhor para produção

### 9️⃣ Agent Defaults
```env
DEFAULT_TEMPERATURE=0.7    # Temperatura padrão dos LLMs
DEFAULT_MAX_TOKENS=2000    # Max tokens padrão
```

## 🔍 Como Usar no Código

### Acessar configurações:
```python
from app.core.config import settings

# Usar valores
api_key = settings.openai_api_key
db_url = settings.database_url
temperature = settings.default_temperature
```

### Exemplo completo:
```python
# app/services/llm/openai_provider.py
from app.core.config import settings

class OpenAIProvider:
    def __init__(self, api_key: str = None):
        # Usa API key do .env se não fornecida
        self.api_key = api_key or settings.openai_api_key
```

## 🐳 Docker vs Local

### Local Development
```env
DATABASE_URL=postgresql://user:pass@localhost:5432/agentbuilder
REDIS_URL=redis://localhost:6379/0
```

### Docker Compose
```env
DATABASE_URL=postgresql://user:pass@postgres:5432/agentbuilder
REDIS_URL=redis://redis:6379/0
```

**Nota**: Use nomes de serviços do docker-compose como hosts!

## ✅ Validação

O Pydantic valida automaticamente:
- ✅ Tipos corretos (int, bool, str, etc)
- ✅ Formato de URLs
- ✅ Valores obrigatórios
- ❌ Erro se configuração inválida

Exemplo:
```python
# Isso falha se DATABASE_URL não for uma URL válida
database_url: PostgresDsn = Field(...)
```

## 🎯 Boas Práticas

### ✅ Faça
- Copie .env.example para .env
- Adicione .env ao .gitignore
- Use valores padrão sensatos em config.py
- Documente novas variáveis no .env.example
- Mude SECRET_KEY em produção

### ❌ Não Faça
- Commitar .env no git
- Hard-coded API keys no código
- Valores de produção no .env.example
- Ignorar erros de validação

## 🔐 Segurança

### API Keys
- ⚠️ **NUNCA** commite API keys no git
- ✅ Use .env para desenvolvimento
- ✅ Use variáveis de ambiente no CI/CD
- ✅ Use secrets manager em produção (AWS Secrets Manager, etc)

### SECRET_KEY
```bash
# Gerar uma nova secret key segura:
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## 📝 Checklist de Setup

- [ ] Copiar .env.example para .env
- [ ] Adicionar pelo menos uma API key de LLM
- [ ] Configurar DATABASE_URL (se não usar Docker)
- [ ] (Opcional) Configurar REDIS_URL
- [ ] (Produção) Mudar SECRET_KEY
- [ ] Verificar se .env está no .gitignore

## 🆘 Troubleshooting

### "No API key found"
```bash
# Verifique se adicionou no .env
cat .env | grep API_KEY

# Verifique se o .env está na raiz do projeto
ls -la .env
```

### "Database connection failed"
```bash
# Verifique se PostgreSQL está rodando
docker ps | grep postgres

# Verifique DATABASE_URL no .env
cat .env | grep DATABASE_URL
```

### "Settings validation error"
```bash
# Veja qual campo está inválido
python -c "from app.core.config import settings; print(settings)"
```

## 📚 Referências

- [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [The Twelve-Factor App - Config](https://12factor.net/config)
- [Environment Variables Best Practices](https://www.doppler.com/blog/environment-variables-best-practices)

---

**Dica**: Sempre que adicionar uma nova configuração, atualize tanto `config.py` quanto `.env.example`!

