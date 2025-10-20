# Setup: setup.sh vs Make Commands

Este documento explica a diferença entre usar `./setup.sh` e os comandos `make`.

## 🤔 Por Que Dois Métodos?

### `setup.sh` - Script Completo e Interativo

**Propósito**: Setup completo e automatizado com assistência interativa.

**O que faz**:
```bash
✓ Detecta e instala Poetry se necessário
✓ Instala todas as dependências
✓ Cria arquivo .env se não existir
✓ Pergunta se quer iniciar PostgreSQL com Docker
✓ Aguarda o banco estar pronto (sleep 5)
✓ Inicializa banco com pgvector
✓ Roda migrações
✓ Popula templates
✓ Mostra mensagens de ajuda personalizadas
```

**Quando usar**:
- ✅ Primeira vez configurando o projeto
- ✅ Setup em novo ambiente/máquina
- ✅ Quer assistência interativa (pergunta sobre Docker)
- ✅ Prefere um único comando que faz tudo

**Exemplo**:
```bash
./setup.sh
# Interage com você, configura tudo automaticamente
```

---

### `make` - Comandos Modulares e Granulares

**Propósito**: Comandos individuais para controle fino e desenvolvimento.

**O que oferece**:
```bash
make install    # Apenas instala dependências
make init-db    # Apenas inicializa banco
make migrate    # Apenas roda migrações
make seed       # Apenas popula templates
make setup      # Combina: install + init-db + migrate + seed
```

**Quando usar**:
- ✅ Já tem o ambiente configurado
- ✅ Quer rodar apenas uma parte específica
- ✅ Desenvolvimento contínuo
- ✅ Integração com CI/CD
- ✅ Prefere comandos explícitos

**Exemplo**:
```bash
# Instalar apenas as dependências
make install

# Ou fazer setup completo (sem interatividade)
make setup

# Ou comandos individuais
make migrate
make seed
```

## 📊 Comparação Rápida

| Aspecto | `./setup.sh` | `make setup` |
|---------|--------------|--------------|
| **Interatividade** | ✅ Sim (pergunta sobre Docker) | ❌ Não |
| **Instala Poetry** | ✅ Sim, automaticamente | ✅ Sim, se necessário |
| **Inicia Docker** | ✅ Pergunta ao usuário | ❌ Não |
| **Mensagens de Ajuda** | ✅ Detalhadas | ✅ Básicas |
| **Modularidade** | ❌ Tudo ou nada | ✅ Comandos separados |
| **CI/CD Friendly** | ⚠️ Requer input | ✅ Sim |
| **Melhor Para** | Primeira configuração | Desenvolvimento |

## 🎯 Recomendações

### Para Iniciantes / Primeira Vez
```bash
./setup.sh
```
→ Mais amigável, interativo, cuida de tudo.

### Para Desenvolvedores
```bash
make setup      # Ou comandos individuais
make run-ui
```
→ Mais controle, rápido, sem interatividade.

### Para CI/CD
```bash
make install
make migrate
make test
```
→ Não-interativo, previsível, modular.

## 💡 Por Que Manter Ambos?

1. **setup.sh**: Experiência guiada para novos usuários
2. **make**: Ferramentas modulares para desenvolvimento

Eles **não se contradizem**, mas **complementam**:
- Use `setup.sh` para começar
- Use `make` para trabalhar no dia-a-dia

## 🔧 Simplificação Possível

Se preferir **apenas Make**, você pode:

```bash
# Remover setup.sh e usar apenas:
make setup      # Setup completo
make run-ui     # Rodar aplicação
```

**Prós**: Menos arquivos, mais consistente  
**Contras**: Perde a interatividade (Docker, mensagens)

## 🎓 Conclusão

Ambos são válidos! Escolha baseado no seu caso de uso:

- **Novo no projeto?** → `./setup.sh`
- **Desenvolvendo?** → `make [comando]`
- **Automatizando?** → `make [comando]`

---

**Atalho**: Se quiser apenas um, use `make setup` e remova `setup.sh`. Mas ambos têm seu valor! 😊

