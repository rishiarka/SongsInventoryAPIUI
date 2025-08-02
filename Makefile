.PHONY: help install install-dev setup-db run-api run-ui test test-cov format lint type-check quality clean

# Default target
help:
	@echo "Songs Inventory Management System - Development Commands"
	@echo ""
	@echo "Setup Commands:"
	@echo "  install      Install production dependencies"
	@echo "  install-dev  Install development dependencies"
	@echo "  setup-db     Set up database and run migrations"
	@echo ""
	@echo "Run Commands:"
	@echo "  run-api      Run FastAPI server (development)"
	@echo "  run-ui       Run Streamlit UI (development)"
	@echo "  run-all      Run both API and UI servers"
	@echo ""
	@echo "Quality Commands:"
	@echo "  format       Format code with Black and isort"
	@echo "  lint         Lint code with ruff"
	@echo "  type-check   Run type checking with mypy"
	@echo "  quality      Run all quality checks"
	@echo ""
	@echo "Testing Commands:"
	@echo "  test         Run tests"
	@echo "  test-cov     Run tests with coverage"
	@echo "  test-watch   Run tests in watch mode"
	@echo ""
	@echo "Database Commands:"
	@echo "  db-init      Initialize database"
	@echo "  db-migrate   Run database migrations"
	@echo "  db-seed      Seed database with sample data"
	@echo ""
	@echo "Utility Commands:"
	@echo "  clean        Clean up generated files"
	@echo "  docs         Generate API documentation"

# Installation
install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -e ".[dev]"

# Database setup
setup-db:
	python scripts/setup_database.py
	python scripts/seed_data.py

db-init:
	python scripts/setup_database.py

db-migrate:
	alembic upgrade head

db-seed:
	python scripts/seed_data.py

# Run commands
run-api:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

run-ui:
	streamlit run streamlit_app/main.py --server.port 8501

run-all:
	@echo "Starting both API and UI servers..."
	@echo "API will be available at: http://localhost:8000"
	@echo "UI will be available at: http://localhost:8501"
	@echo "Press Ctrl+C to stop both servers"
	@trap 'kill %1 %2' SIGINT; \
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 & \
	streamlit run streamlit_app/main.py --server.port 8501 & \
	wait

# Quality checks
format:
	black .
	isort .

lint:
	ruff check .

type-check:
	mypy app/ streamlit_app/ tests/

quality: format lint type-check
	@echo "✅ All quality checks passed!"

# Testing
test:
	pytest

test-cov:
	pytest --cov=app --cov=streamlit_app --cov-report=html --cov-report=term

test-watch:
	pytest --watch

# Documentation
docs:
	@echo "API documentation available at: http://localhost:8000/docs"
	@echo "ReDoc documentation available at: http://localhost:8000/redoc"

# Cleanup
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete
	find . -type f -name ".coverage" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name "htmlcov" -exec rm -rf {} +
	@echo "🧹 Cleanup completed!"

# Development workflow
dev-setup: install-dev setup-db
	@echo "✅ Development environment setup completed!"
	@echo "Run 'make run-all' to start both servers"

# Pre-commit setup
setup-pre-commit:
	pre-commit install
	@echo "✅ Pre-commit hooks installed!"

# Docker commands
docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f 