.PHONY: help install setup run-ui run-api test lint format clean docker-build docker-up docker-down migrate seed init-db

help:
	@echo "🤖 Agent Builder Platform - Commands"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make install       - Install dependencies with Poetry"
	@echo "  make setup         - Complete setup (install + db + migrate + seed)"
	@echo "  make init-db       - Initialize database with pgvector"
	@echo "  make migrate       - Run database migrations"
	@echo "  make seed          - Seed database with templates"
	@echo ""
	@echo "Running:"
	@echo "  make run-ui        - Run Gradio UI (port 7860)"
	@echo "  make run-api       - Run FastAPI server (port 8000)"
	@echo ""
	@echo "Development:"
	@echo "  make test          - Run tests"
	@echo "  make lint          - Run linters"
	@echo "  make format        - Format code"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build  - Build Docker images"
	@echo "  make docker-up     - Start Docker containers"
	@echo "  make docker-down   - Stop Docker containers"
	@echo "  make docker-logs   - View Docker logs"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean         - Clean up files"
	@echo ""
	@echo "📚 Documentation: ./docs/"

install:
	@echo "📦 Installing dependencies..."
	@command -v poetry >/dev/null 2>&1 || pip install poetry
	poetry install

setup: install init-db migrate seed
	@echo ""
	@echo "✅ Setup complete!"
	@echo "📝 Don't forget to edit .env with your API keys"
	@echo "🚀 Run 'make run-ui' to start the Gradio interface"

run-ui:
	python run_gradio.py

run-api:
	python run_api.py

test:
	poetry run pytest tests/ -v

lint:
	poetry run ruff check app/
	poetry run mypy app/

format:
	poetry run black app/ tests/
	poetry run ruff check --fix app/

migrate:
	alembic upgrade head

seed:
	python scripts/seed_templates.py

init-db:
	python scripts/init_db.py

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +

all: setup run-ui

