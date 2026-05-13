# ══════════════════════════════════════════════════════════════════════════════
#  MLOps Workshop — Makefile
#  Usage: make <target>   |   make help
# ══════════════════════════════════════════════════════════════════════════════

VENV         := .venv
PYTHON       := $(VENV)/bin/python
PIP          := $(VENV)/bin/pip
UVICORN      := $(VENV)/bin/uvicorn
MLFLOW_BIN   := $(VENV)/bin/mlflow
PYTEST       := $(VENV)/bin/pytest
FLAKE8       := $(VENV)/bin/flake8
BLACK        := $(VENV)/bin/black
ISORT        := $(VENV)/bin/isort
MYPY         := $(VENV)/bin/mypy

API_PORT     := 8000
API_LOG      := /tmp/iris-api.log
MLFLOW_PORT  := 5000
MLFLOW_DB    := mlflow-local.db
MLFLOW_ARTIFACTS := mlruns-local
MLFLOW_PID   := /tmp/iris-mlflow.pid
MLFLOW_START_WAIT := 60
PROM_PORT    := 9090
GRAFANA_PORT := 3000
IMAGE_NAME   := mlops-iris
IMAGE_TAG    := latest

FEATURES     ?= 5.1,3.5,1.4,0.2
N_ESTIMATORS ?= 100
MAX_DEPTH    ?= 5
SRC_FILES    := main.py api.py
TEST_FILES   := tests/

.PHONY: all setup install \
        preprocess train evaluate predict retrain \
	api api-stop mlflow mlflow-stop stop-local notebook \
        lint lint-flake8 lint-black lint-isort lint-mypy format \
        test test-pipeline test-api test-cov \
        docker-build docker-run docker-api \
        compose-up compose-down compose-logs \
        monitoring-up monitoring-down \
        clean help

# ── Default ───────────────────────────────────────────────────────────────────
all: setup install lint test retrain api   ## Full setup → lint → test → train → API

# ── Environment ───────────────────────────────────────────────────────────────
setup:            ## Create Python virtual environment
	python3 -m venv $(VENV)
	@echo "✓ venv created at $(VENV)/"

install: setup    ## Install all dependencies (ML + API + monitoring + test/lint)
	$(PIP) install --upgrade pip -q
	$(PIP) install -r requirements.txt
	@echo "✓ All dependencies installed (includes prometheus-client)"

# ── ML Pipeline ───────────────────────────────────────────────────────────────
preprocess:       ## Run preprocessing step and print dataset stats
	$(PYTHON) main.py preprocess

train:            ## Train model, save to models/, log to MLflow
	$(PYTHON) main.py train

evaluate:         ## Evaluate saved model — print accuracy + classification report
	$(PYTHON) main.py evaluate

predict:          ## Run single-sample prediction (override: FEATURES="6.7,3.1,5.6,2.4")
	@echo "  Input features : $(FEATURES)"
	$(PYTHON) main.py predict --features "$(FEATURES)"

retrain: mlflow   ## Full pipeline: preprocess → train → evaluate → save → MLflow
	$(PYTHON) main.py retrain

# ── API ───────────────────────────────────────────────────────────────────────
api:              ## Start FastAPI + Prometheus /metrics endpoint (port $(API_PORT))
	@if curl -sf http://127.0.0.1:$(API_PORT)/health >/dev/null; then \
		echo "✓ API already running → http://127.0.0.1:$(API_PORT)"; \
		echo "  Docs    → http://127.0.0.1:$(API_PORT)/docs"; \
		echo "  Metrics → http://127.0.0.1:$(API_PORT)/metrics"; \
		exit 0; \
	fi
	@nohup $(UVICORN) api:app --host 0.0.0.0 --port $(API_PORT) \
		> $(API_LOG) 2>&1 &
	@for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do \
		if curl -sf http://127.0.0.1:$(API_PORT)/health >/dev/null; then \
			break; \
		fi; \
		sleep 1; \
	done
	@if curl -sf http://127.0.0.1:$(API_PORT)/health >/dev/null; then \
		echo "✓ API     → http://127.0.0.1:$(API_PORT)"; \
		echo "  Also    → http://localhost:$(API_PORT)"; \
		echo "  Docs    → http://127.0.0.1:$(API_PORT)/docs"; \
		echo "  Metrics → http://127.0.0.1:$(API_PORT)/metrics"; \
		echo "  Log file  → $(API_LOG)"; \
	else \
		echo "✗ API failed to start. Last logs:"; \
		tail -n 40 $(API_LOG) || true; \
		exit 1; \
	fi

api-stop:         ## Stop background API process
	@pkill -f "[u]vicorn api:app" 2>/dev/null || echo "No API process running"

# ── MLflow ────────────────────────────────────────────────────────────────────
mlflow:           ## Launch MLflow tracking UI (port $(MLFLOW_PORT))
	@if curl -sf http://localhost:$(MLFLOW_PORT)/ >/dev/null; then \
		echo "✓ MLflow already running → http://127.0.0.1:$(MLFLOW_PORT)"; \
		exit 0; \
	fi
	@mkdir -p $(MLFLOW_ARTIFACTS)
	@nohup $(MLFLOW_BIN) server \
		--backend-store-uri sqlite:///$(MLFLOW_DB) \
		--default-artifact-root ./$(MLFLOW_ARTIFACTS) \
		--host 0.0.0.0 \
		--port $(MLFLOW_PORT) \
		> /tmp/iris-mlflow.log 2>&1 &
	@echo $$! > $(MLFLOW_PID)
	@for i in $$(seq 1 $(MLFLOW_START_WAIT)); do \
		if curl -sf http://localhost:$(MLFLOW_PORT)/ >/dev/null; then break; fi; \
		sleep 1; \
	done
	@if curl -sf http://localhost:$(MLFLOW_PORT)/ >/dev/null; then \
		echo "✓ MLflow UI → http://127.0.0.1:$(MLFLOW_PORT)"; \
		echo "  Also     → http://localhost:$(MLFLOW_PORT)"; \
		echo "  PID file  → $(MLFLOW_PID)"; \
		echo "  Log file  → /tmp/iris-mlflow.log"; \
	else \
		echo "✗ MLflow failed to start. Last logs:"; \
		rm -f $(MLFLOW_PID); \
		tail -n 40 /tmp/iris-mlflow.log || true; \
		exit 1; \
	fi

mlflow-stop:      ## Stop local MLflow process
	@if [ -f $(MLFLOW_PID) ]; then rm -f $(MLFLOW_PID); fi; \
	if command -v lsof >/dev/null 2>&1; then \
		pids=$$(lsof -ti tcp:$(MLFLOW_PORT) -sTCP:LISTEN 2>/dev/null || true); \
		if [ -n "$$pids" ]; then \
			kill $$pids 2>/dev/null || true; \
			for i in 1 2 3 4 5; do \
				remaining=$$(lsof -ti tcp:$(MLFLOW_PORT) -sTCP:LISTEN 2>/dev/null || true); \
				[ -z "$$remaining" ] && break; \
				sleep 1; \
			done; \
			remaining=$$(lsof -ti tcp:$(MLFLOW_PORT) -sTCP:LISTEN 2>/dev/null || true); \
			if [ -n "$$remaining" ]; then kill -9 $$remaining 2>/dev/null || true; fi; \
			echo "✓ Stopped MLflow process on port $(MLFLOW_PORT)"; \
		else \
			echo "No MLflow process running"; \
		fi; \
	else \
		echo "lsof not found; cannot verify MLflow process on port $(MLFLOW_PORT)"; \
	fi

stop-local:       ## Stop local API and MLflow processes
	@$(MAKE) api-stop
	@$(MAKE) mlflow-stop

# ── Notebook ──────────────────────────────────────────────────────────────────
notebook:         ## Open the EDA exploration notebook in Jupyter
	$(VENV)/bin/jupyter notebook notebook_exploration.ipynb

# ── Linting & Code Quality ────────────────────────────────────────────────────
lint: lint-flake8 lint-black lint-isort   ## Run all linters (flake8 + black + isort)

lint-flake8:      ## Flake8 — style and error checker
	@echo "── flake8 ──────────────────────────────────────────"
	$(FLAKE8) $(SRC_FILES) $(TEST_FILES)
	@echo "✓ flake8 passed"

lint-black:       ## Black — check code formatting (read-only)
	@echo "── black ───────────────────────────────────────────"
	$(BLACK) --check --diff $(SRC_FILES)
	@echo "✓ black passed"

lint-isort:       ## isort — check import ordering (read-only)
	@echo "── isort ───────────────────────────────────────────"
	$(ISORT) --check-only --diff $(SRC_FILES)
	@echo "✓ isort passed"

lint-mypy:        ## mypy — static type checker
	@echo "── mypy ────────────────────────────────────────────"
	$(MYPY) $(SRC_FILES) --ignore-missing-imports
	@echo "✓ mypy passed"

format:           ## Auto-format code in-place (isort then Black)
	$(ISORT) $(SRC_FILES)
	$(BLACK) $(SRC_FILES)
	@echo "✓ Code formatted"

# ── Tests ─────────────────────────────────────────────────────────────────────
test: test-pipeline test-api   ## Run all unit tests

test-pipeline:    ## Unit tests for pipeline functions (preprocess/train/evaluate/predict)
	$(PYTEST) tests/test_pipeline.py -v

test-api:         ## Unit tests for FastAPI endpoints
	$(PYTEST) tests/test_api.py -v

test-cov:         ## All tests + HTML coverage report (htmlcov/)
	$(PYTEST) $(TEST_FILES) -v \
	  --cov=main --cov=api \
	  --cov-report=term-missing \
	  --cov-report=html:htmlcov
	@echo "✓ Coverage report: htmlcov/index.html"

# ── Docker ────────────────────────────────────────────────────────────────────
docker-build:     ## Build Docker image
	docker build -t $(IMAGE_NAME):$(IMAGE_TAG) .

docker-run:       ## Run retrain pipeline inside Docker
	docker run --rm \
		-e N_ESTIMATORS=$(N_ESTIMATORS) \
		-e MAX_DEPTH=$(MAX_DEPTH) \
		-e ARTIFACT_DIR=/mlruns/tmp-artifacts \
		-v $(PWD)/models:/app/models \
		-v $(PWD)/mlruns:/mlruns \
		$(IMAGE_NAME):$(IMAGE_TAG) python main.py retrain

docker-api:       ## Serve API inside Docker on port $(API_PORT)
	docker run --rm -d \
		-p $(API_PORT):8000 \
		-v $(PWD)/models:/app/models \
		--name iris-api \
		$(IMAGE_NAME):$(IMAGE_TAG) uvicorn api:app --host 0.0.0.0 --port 8000
	@echo "✓ API     → http://localhost:$(API_PORT)/docs"
	@echo "  Metrics → http://localhost:$(API_PORT)/metrics"

# ── Docker Compose (full stack including monitoring) ──────────────────────────
compose-up:       ## Start FULL stack: MLflow + Trainer + API + Prometheus + Grafana
	docker-compose up --build -d
	@echo ""
	@echo "  ✓ MLflow     → http://localhost:$(MLFLOW_PORT)"
	@echo "  ✓ API        → http://localhost:$(API_PORT)/docs"
	@echo "  ✓ Prometheus → http://localhost:$(PROM_PORT)"
	@echo "  ✓ Grafana    → http://localhost:$(GRAFANA_PORT)  (admin / admin)"
	@echo ""

compose-down:     ## Stop all compose services
	docker-compose down

compose-logs:     ## Tail logs from all compose services
	docker-compose logs -f

# ── Monitoring only (Prometheus + Grafana, API must already be running) ───────
monitoring-up:    ## Start Prometheus + Grafana only (requires API on :$(API_PORT))
	docker-compose up -d prometheus grafana
	@echo "✓ Prometheus → http://localhost:$(PROM_PORT)"
	@echo "✓ Grafana    → http://localhost:$(GRAFANA_PORT)  (admin / admin)"

monitoring-down:  ## Stop Prometheus + Grafana
	docker-compose stop prometheus grafana

# ── Utilities ─────────────────────────────────────────────────────────────────
clean:            ## Remove venv, cache, models, mlruns, coverage
	rm -rf $(VENV) __pycache__ .pytest_cache .mypy_cache htmlcov
	rm -f models/*.pkl .coverage
	find . -name "*.pyc" -delete
	@echo "✓ Clean"

help:             ## Show all targets with descriptions
	@echo ""
	@echo "  MLOps Workshop — Available Makefile targets"
	@echo "  ═══════════════════════════════════════════════════════"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "  Overridable variables:"
	@echo "    make predict FEATURES=\"6.7,3.1,5.6,2.4\""
	@echo "    make docker-run N_ESTIMATORS=200 MAX_DEPTH=10"
	@echo ""
