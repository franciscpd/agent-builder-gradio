# 🐳 Docker Deployment Guide

Guia completo para deploy com Docker.

## 🎯 Arquitetura Docker

```
docker-compose.yml
    ├── postgres (pgvector)
    ├── redis (cache)
    ├── app (Gradio UI)
    └── api (FastAPI)
```

Ambos `app` e `api` usam a **mesma imagem**, mas com `APP_MODE` diferente!

---

## 🔧 Sistema de Entrypoint

### Como Funciona

```
Container Start
    ↓
/entrypoint.sh (script único)
    ↓
1. Wait for database (pg_isready)
2. Run migrations (if SKIP_MIGRATIONS=false)
3. Seed templates (if SEED_TEMPLATES=true)
4. Start app based on APP_MODE
```

### Variáveis de Controle

| Variável | Valores | Padrão | Descrição |
|----------|---------|--------|-----------|
| `APP_MODE` | gradio, api, both | gradio | Qual aplicação iniciar |
| `SKIP_MIGRATIONS` | true, false | false | Pular migrations? |
| `SEED_TEMPLATES` | true, false | true | Popular templates? |

### Modos de Execução

#### Modo: gradio (Padrão)
```yaml
environment:
  APP_MODE: gradio
```
→ Inicia Gradio UI na porta 7860

#### Modo: api
```yaml
environment:
  APP_MODE: api
```
→ Inicia FastAPI na porta 8000

#### Modo: both (Não Recomendado)
```yaml
environment:
  APP_MODE: both
```
→ Inicia ambos (API em background, Gradio em foreground)

⚠️ **Nota**: Para produção, use containers separados (como no docker-compose.yml)

---

## 🚀 Quick Start

### Setup Básico

```bash
# 1. Configurar
cp .env.example .env
nano .env  # Adicione OPENAI_API_KEY

# 2. Iniciar
docker-compose up -d

# 3. Ver logs
docker-compose logs -f app

# 4. Acessar
# Gradio: http://localhost:7860
# API: http://localhost:8000
```

### Apenas Gradio UI

```bash
docker-compose up -d postgres redis app
```

### Apenas FastAPI

```bash
docker-compose up -d postgres redis api
```

### Todos os Serviços

```bash
docker-compose up -d
```

---

## 🔧 Configuração Avançada

### Customizar Startup

**docker-compose.yml**:
```yaml
app:
  environment:
    APP_MODE: gradio
    SKIP_MIGRATIONS: "false"  # Rode migrations
    SEED_TEMPLATES: "true"    # Popule templates
    GRADIO_PORT: 7860
    
api:
  environment:
    APP_MODE: api
    SKIP_MIGRATIONS: "true"   # App já rodou
    SEED_TEMPLATES: "false"
    API_PORT: 8000
```

### Override de Command

Se precisar executar algo diferente:

```yaml
app:
  command: python custom_script.py
  # Sobrescreve entrypoint completamente
```

Ou:

```yaml
app:
  entrypoint: /bin/bash
  command: -c "alembic upgrade head && python -m app.ui.main"
  # Sobrescreve entrypoint, mantém controle
```

### Development Mode

```yaml
app:
  environment:
    APP_MODE: gradio
    DEBUG: "true"
    ENV: development
  volumes:
    - ./app:/app/app  # Hot reload
```

---

## 📊 Vantagens do Entrypoint

### Antes (Sem Entrypoint)

```yaml
# Dockerfile
CMD ["python", "-m", "app.ui.main"]

# docker-compose.yml (app)
command: sh -c "migrations && python -m app.ui.main"

# docker-compose.yml (api)  
command: sh -c "uvicorn app.api.main:app"
```

**Problemas**:
- ❌ Duplicação de lógica
- ❌ Migrations em múltiplos lugares
- ❌ Difícil de manter
- ❌ Não flexível

### Depois (Com Entrypoint) ✅

```yaml
# Dockerfile
ENTRYPOINT ["/entrypoint.sh"]

# docker-compose.yml (app)
environment:
  APP_MODE: gradio

# docker-compose.yml (api)
environment:
  APP_MODE: api
```

**Benefícios**:
- ✅ DRY (Don't Repeat Yourself)
- ✅ Migrations centralizadas
- ✅ Fácil de manter
- ✅ Muito flexível
- ✅ Menos código no docker-compose

---

## 🧪 Testes

### Testar Modo Gradio

```bash
docker run -it --rm \
  -e APP_MODE=gradio \
  -e DATABASE_URL=postgresql://user:pass@host/db \
  -e OPENAI_API_KEY=sk-xxx \
  -p 7860:7860 \
  gradio-app
```

### Testar Modo API

```bash
docker run -it --rm \
  -e APP_MODE=api \
  -e DATABASE_URL=postgresql://user:pass@host/db \
  -e OPENAI_API_KEY=sk-xxx \
  -p 8000:8000 \
  gradio-app
```

### Debug do Entrypoint

```bash
# Ver logs detalhados
docker-compose logs -f app | grep "🤖\|✅\|❌"

# Executar comandos no container
docker-compose exec app bash
```

---

## 🔍 Troubleshooting

### Container não inicia

```bash
# Ver logs
docker-compose logs app

# Verificar entrypoint
docker-compose exec app cat /entrypoint.sh

# Verificar permissões
docker-compose exec app ls -la /entrypoint.sh
```

### Migrations não rodam

```bash
# Verificar DATABASE_URL
docker-compose exec app env | grep DATABASE

# Rodar manualmente
docker-compose exec app alembic upgrade head
```

### Modo errado

```bash
# Verificar APP_MODE
docker-compose exec app env | grep APP_MODE

# Override temporário
docker-compose run -e APP_MODE=api app
```

---

## 📝 Customização

### Adicionar Lógica no Entrypoint

Edite `docker/entrypoint.sh`:

```bash
# Exemplo: Backup antes de migrations
echo "💾 Backing up database..."
pg_dump $DATABASE_URL > /backup/backup.sql

# Exemplo: Verificar API keys
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  Warning: OPENAI_API_KEY not set"
fi

# Exemplo: Load fixtures
if [ "$LOAD_FIXTURES" = "true" ]; then
    python scripts/load_fixtures.py
fi
```

### Múltiplos Entrypoints

Você pode ter entrypoints diferentes:

```dockerfile
COPY docker/entrypoint-prod.sh /entrypoint-prod.sh
COPY docker/entrypoint-dev.sh /entrypoint-dev.sh

# No docker-compose
entrypoint: /entrypoint-dev.sh  # ou prod
```

---

## 🎯 Best Practices

### ✅ Faça

1. **Use variáveis de ambiente** para controle
2. **Centralize lógica** no entrypoint
3. **Aguarde dependências** (database, redis)
4. **Log claramente** cada etapa
5. **Falhe rápido** (set -e no script)

### ❌ Não Faça

1. Hard-code valores no entrypoint
2. Rode migrations em múltiplos containers
3. Ignore erros (use set -e)
4. Faça operações pesadas no entrypoint
5. Tenha lógica complexa (mova para scripts Python)

---

## 📚 Referências

- [Docker Entrypoint Best Practices](https://docs.docker.com/engine/reference/builder/#entrypoint)
- [12 Factor App - Config](https://12factor.net/config)
- [Docker Compose Environment Variables](https://docs.docker.com/compose/environment-variables/)

---

**Resultado**: Sistema limpo, flexível e fácil de manter! 🎉

