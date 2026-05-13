"""
MLOps Workshop - api.py
REST API for the Iris Classification model (FastAPI + Uvicorn).

Endpoints:
  GET  /health
  GET  /model/info
  GET  /metrics          ← Prometheus scrape endpoint (NEW)
  POST /predict
  POST /predict/batch
    POST /retrain
"""

import logging
import os
import time
from contextlib import asynccontextmanager
from typing import List

import joblib
import psutil
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    REGISTRY,
    Counter,
    Gauge,
    Histogram,
    Info,
    generate_latest,
)
from pydantic import BaseModel, Field

from main import CLASSES, MODEL_PATH, SCALER_PATH, predict, retrain

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

# ── Prometheus metrics ────────────────────────────────────────────────────────
# Each metric is defined once at module level.

# Total HTTP requests broken down by method, endpoint, HTTP status
REQUEST_COUNT = Counter(
    "iris_api_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "http_status"],
)

# Request latency histogram — used to compute p50 / p95 / p99 in Grafana
REQUEST_LATENCY = Histogram(
    "iris_api_request_duration_seconds",
    "HTTP request latency in seconds",
    ["endpoint"],
    buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5],
)

# Per-species prediction counter — a rising imbalance signals distribution drift
PREDICTION_COUNT = Counter(
    "iris_predictions_total",
    "Total predictions by predicted species",
    ["species"],
)

# Confidence score histogram — a drift towards lower confidence means the model
# is becoming uncertain: a proxy for data drift without ground-truth labels
PREDICTION_CONFIDENCE = Histogram(
    "iris_prediction_confidence",
    "Confidence score of each prediction",
    buckets=[0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 0.99, 1.0],
)

# How many retrain cycles have completed
RETRAIN_COUNT = Counter(
    "iris_retrains_total",
    "Total retrain cycles triggered via API",
    ["status"],  # "success" or "failure"
)

# Gauge: last known accuracy — Grafana shows a live needle/gauge panel
LAST_ACCURACY = Gauge(
    "iris_last_retrain_accuracy",
    "Accuracy of the most recently trained model",
)

# Static model metadata label (updated after every retrain)
MODEL_INFO = Info(
    "iris_model",
    "Information about the currently loaded model",
)

# ── System metrics (CPU, memory, disk) ─────────────────────────────────────────

# CPU usage percentage (0-100)
CPU_USAGE = Gauge(
    "iris_system_cpu_percent",
    "CPU usage percentage",
)

# Memory usage in bytes
MEMORY_USAGE = Gauge(
    "iris_system_memory_bytes",
    "Memory usage in bytes",
)

# Memory percentage (0-100)
MEMORY_PERCENT = Gauge(
    "iris_system_memory_percent",
    "Memory usage percentage",
)

# Available memory in bytes
MEMORY_AVAILABLE = Gauge(
    "iris_system_memory_available_bytes",
    "Available memory in bytes",
)

# Disk usage in bytes
DISK_USAGE = Gauge(
    "iris_system_disk_bytes",
    "Disk usage in bytes",
)

# Disk percentage (0-100)
DISK_PERCENT = Gauge(
    "iris_system_disk_percent",
    "Disk usage percentage",
)

# API process uptime in seconds
API_UPTIME = Gauge(
    "iris_api_uptime_seconds",
    "API process uptime in seconds",
)


# ── Utility: collect and update system metrics ──────────────────────────────────


def update_system_metrics():
    """Collect current system metrics and update Prometheus gauges."""
    try:
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=0.1)
        CPU_USAGE.set(cpu_percent)

        # Memory metrics
        memory = psutil.virtual_memory()
        MEMORY_USAGE.set(memory.used)
        MEMORY_PERCENT.set(memory.percent)
        MEMORY_AVAILABLE.set(memory.available)

        # Disk metrics (root partition)
        disk = psutil.disk_usage("/")
        DISK_USAGE.set(disk.used)
        DISK_PERCENT.set(disk.percent)

    except Exception as exc:
        log.warning("Failed to collect system metrics: %s", exc)


# ── Pydantic schemas ──────────────────────────────────────────────────────────


class PredictRequest(BaseModel):
    sepal_length: float = Field(
        ...,
        description="Sepal length in cm",
        json_schema_extra={"example": 5.1},
    )
    sepal_width: float = Field(
        ...,
        description="Sepal width in cm",
        json_schema_extra={"example": 3.5},
    )
    petal_length: float = Field(
        ...,
        description="Petal length in cm",
        json_schema_extra={"example": 1.4},
    )
    petal_width: float = Field(
        ...,
        description="Petal width in cm",
        json_schema_extra={"example": 0.2},
    )


class PredictResponse(BaseModel):
    species: str
    confidence: float
    probabilities: dict


class BatchPredictRequest(BaseModel):
    samples: List[PredictRequest]


class RetrainResponse(BaseModel):
    status: str
    accuracy: float
    message: str


class HealthResponse(BaseModel):
    status: str
    model_ready: bool


class ModelInfoResponse(BaseModel):
    model_type: str
    classes: List[str]
    model_path: str
    scaler_path: str


# ── App lifespan ──────────────────────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("Starting Iris Classification API (with Prometheus metrics)...")
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        MODEL_INFO.info(
            {
                "model_type": type(model).__name__,
                "classes": ",".join(CLASSES),
                "model_path": MODEL_PATH,
            }
        )
        log.info("Model loaded: %s", MODEL_PATH)
    else:
        log.warning("No model file found. Run /retrain or 'make train' first.")
    # Mark app startup time for uptime tracking
    app.state.start_time = time.time()
    yield
    log.info("Shutting down API.")


app = FastAPI(
    title="Iris Classification API",
    description=(
        "MLOps Workshop — REST API for Iris species prediction.\n\n"
        "Metrics are exposed at `/metrics` for Prometheus scraping."
    ),
    version="2.0.0",
    lifespan=lifespan,
)


# ── Middleware: instrument every request automatically ────────────────────────


@app.middleware("http")
async def prometheus_middleware(request: Request, call_next):
    """Record latency and request count for every endpoint."""
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start

    path = request.url.path
    REQUEST_LATENCY.labels(endpoint=path).observe(duration)
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=path,
        http_status=str(response.status_code),
    ).inc()
    return response


# ── Routes ────────────────────────────────────────────────────────────────────


@app.get("/metrics", tags=["Monitoring"])
def metrics():
    """
    Prometheus scrape endpoint.

    Prometheus polls this URL every 10 s (configured in prometheus.yml).
    Grafana then reads from Prometheus to display live dashboards.
    """
    # Update system metrics before scraping
    update_system_metrics()
    # Update API uptime
    if hasattr(app.state, "start_time"):
        uptime = time.time() - app.state.start_time
        API_UPTIME.set(uptime)
    return Response(generate_latest(REGISTRY), media_type=CONTENT_TYPE_LATEST)


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health():
    """Check service and model availability."""
    model_ready = os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH)
    return {"status": "ok", "model_ready": model_ready}


@app.get("/model/info", response_model=ModelInfoResponse, tags=["System"])
def model_info():
    """Return metadata about the loaded model."""
    if not os.path.exists(MODEL_PATH):
        raise HTTPException(
            status_code=503, detail="Model not found. Run /retrain first."
        )
    model = joblib.load(MODEL_PATH)
    return {
        "model_type": type(model).__name__,
        "classes": CLASSES,
        "model_path": MODEL_PATH,
        "scaler_path": SCALER_PATH,
    }


@app.post("/predict", response_model=PredictResponse, tags=["Prediction"])
def predict_single(req: PredictRequest):
    """Predict the Iris species for a single sample."""
    try:
        features = [
            req.sepal_length,
            req.sepal_width,
            req.petal_length,
            req.petal_width,
        ]
        result = predict(features)

        # ── Record prediction metrics ────────────────────────────────────────
        PREDICTION_COUNT.labels(species=result["species"]).inc()
        PREDICTION_CONFIDENCE.observe(result["confidence"])

        return result
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prediction error: {exc}")


@app.post("/predict/batch", response_model=List[PredictResponse], tags=["Prediction"])
def predict_batch(req: BatchPredictRequest):
    """Predict species for a list of samples."""
    results = []
    for sample in req.samples:
        try:
            features = [
                sample.sepal_length,
                sample.sepal_width,
                sample.petal_length,
                sample.petal_width,
            ]
            result = predict(features)
            PREDICTION_COUNT.labels(species=result["species"]).inc()
            PREDICTION_CONFIDENCE.observe(result["confidence"])
            results.append(result)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=503, detail=str(exc))
    return results


@app.post("/retrain", response_model=RetrainResponse, tags=["Training"])
def retrain_model():
    try:
        log.info("Retrain triggered via API...")
        accuracy = retrain()

        # ── Update Prometheus metrics ────────────────────────────────────────
        LAST_ACCURACY.set(accuracy)
        RETRAIN_COUNT.labels(status="success").inc()

        # Refresh model info label
        if os.path.exists(MODEL_PATH):
            model = joblib.load(MODEL_PATH)
            MODEL_INFO.info(
                {
                    "model_type": type(model).__name__,
                    "classes": ",".join(CLASSES),
                    "model_path": MODEL_PATH,
                }
            )

        return {
            "status": "success",
            "accuracy": round(accuracy, 4),
            "message": f"Model retrained and saved. Accuracy: {accuracy:.4f}",
        }
    except Exception as exc:
        RETRAIN_COUNT.labels(status="failure").inc()
        log.error("Retrain failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Retrain failed: {exc}")
