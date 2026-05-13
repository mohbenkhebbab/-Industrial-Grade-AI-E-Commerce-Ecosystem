# Makefile - Development commands for MLOps Workshop

.PHONY: help setup install dev-install test lint format clean run-api run-trainer docker-build docker-up docker-down logs

help:
	@echo "🚀 MLOps Workshop Commands"
	@echo "=========================="
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make setup              - Setup the project (install venv, dependencies)"
	@echo "  make install            - Install production dependencies"
	@echo "  make dev-install        - Install with dev dependencies"
	@echo ""
	@echo "Code Quality:"
	@echo "  make test               - Run tests with pytest"
	@echo "  make lint               - Check code quality (flake8)"
	@echo "  make format             - Format code (black, isort)"
	@echo "  make format-check       - Check formatting without changes"
	@echo ""
	@echo "Development:"
	@echo "  make run-api            - Run FastAPI dev server"
	@echo "  make run-trainer        - Run ML training pipeline"
	@echo "  make check-config       - Verify configuration"
	@echo "  make check-data         - Check available data"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build       - Build Docker image"
	@echo "  make docker-up          - Start all services (docker-compose)"
	@echo "  make docker-down        - Stop all services"
	@echo "  make logs               - View Docker logs"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean              - Clean cache and temp files"
	@echo "  make clean-all          - Clean everything including venv"
	@echo ""

# ===== SETUP =====
setup:
	@echo "📦 Setting up project..."
	python -m venv venv
	./venv/Scripts/pip install --upgrade pip setuptools wheel
	$(MAKE) dev-install
	@echo "✅ Setup complete!"

install:
	@echo "📦 Installing production dependencies..."
	pip install -r requirements-docker.txt

dev-install: install
	@echo "📦 Installing development dependencies..."
	pip install pytest pytest-cov flake8 black isort

# ===== CODE QUALITY =====
test:
	@echo "🧪 Running tests..."
	pytest tests/ -v --cov=src --cov-report=html
	@echo "📊 Coverage report: htmlcov/index.html"

lint:
	@echo "🔍 Checking code quality..."
	flake8 src api.py main.py config.py --max-line-length=100
	@echo "✅ No issues found!"

format-check:
	@echo "📝 Checking code format..."
	black --check src api.py main.py config.py
	isort --check-only src api.py main.py config.py

format:
	@echo "📝 Formatting code..."
	black src api.py main.py config.py
	isort src api.py main.py config.py
	@echo "✅ Formatted!"

# ===== DEVELOPMENT =====
check-config:
	@echo "⚙️  Configuration:"
	python -c "from config import get_all_config; import json; print(json.dumps(get_all_config(), indent=2, default=str))"

check-data:
	@echo "📊 Data availability:"
	python src/data_loader.py

run-api:
	@echo "🚀 Starting FastAPI dev server..."
	uvicorn api:app --reload --host 0.0.0.0 --port 8000

run-trainer:
	@echo "🚀 Running ML training pipeline..."
	python main.py

# ===== DOCKER =====
docker-build:
	@echo "🐳 Building Docker image..."
	docker-compose build

docker-up:
	@echo "🐳 Starting Docker services..."
	docker-compose up -d
	@echo "📍 Services:"
	@echo "   API:        http://localhost:8000"
	@echo "   MLFlow:     http://localhost:5000"
	@echo "   Prometheus: http://localhost:9090"
	@echo "   Grafana:    http://localhost:3000 (admin/esprit123)"

docker-down:
	@echo "🐳 Stopping Docker services..."
	docker-compose down

logs:
	@echo "📜 Docker logs..."
	docker-compose logs -f

# ===== MAINTENANCE =====
clean:
	@echo "🧹 Cleaning cache and temp files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ipynb_checkpoints" -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete
	find . -name "*.pyo" -delete
	find . -name ".coverage" -delete
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	@echo "✅ Cleaned!"

clean-all: clean
	@echo "🧹 Cleaning everything including venv..."
	rm -rf venv/
	@echo "✅ Complete clean done!"

.DEFAULT_GOAL := help
