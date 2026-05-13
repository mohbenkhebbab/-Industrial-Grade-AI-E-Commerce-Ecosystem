"""
MLOps Workshop - main.py
Iris classification pipeline.

Functions:
  preprocess(data) -> splits and scales data
  train(X_tr, y_tr) -> trains RandomForest and logs to MLflow
  evaluate(model, X_te, y_te) -> accuracy and report
  predict(features) -> single-sample inference
  retrain() -> full retrain cycle and save
"""

import argparse
import json
import logging
import os
import socket
from pathlib import Path
from urllib.parse import urlparse

import joblib
import matplotlib.pyplot as plt
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

N_ESTIMATORS = int(os.getenv("N_ESTIMATORS", 100))
MAX_DEPTH = int(os.getenv("MAX_DEPTH", 5))
TEST_SIZE = float(os.getenv("TEST_SIZE", 0.2))
RANDOM_STATE = 42
MODEL_DIR = os.getenv("MODEL_DIR", "models")
MODEL_PATH = os.path.join(MODEL_DIR, "iris_model.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")
ARTIFACT_DIR = os.getenv("ARTIFACT_DIR", "artifacts")
EXPERIMENT = "iris-classification"
CLASSES = ["setosa", "versicolor", "virginica"]

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(ARTIFACT_DIR, exist_ok=True)
os.makedirs("mlruns-local", exist_ok=True)


def _artifact_path(filename: str) -> str:
    """Return an absolute path for generated artifacts."""
    return str(Path(ARTIFACT_DIR).joinpath(filename).resolve())


def _local_mlflow_uri() -> str:
    """Return local file-based MLflow tracking URI."""
    return f"file:{Path('mlruns-local').resolve().as_posix()}"


def _is_http_tracking_uri(uri: str) -> bool:
    parsed = urlparse(uri)
    return parsed.scheme in {"http", "https"}


def _is_tracking_server_reachable(uri: str, timeout: float = 1.5) -> bool:
    """Quick TCP reachability check for HTTP(S) MLflow tracking URIs."""
    parsed = urlparse(uri)
    host = parsed.hostname
    if not host:
        return False

    if parsed.port is not None:
        port = parsed.port
    else:
        port = 443 if parsed.scheme == "https" else 80

    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _resolve_mlflow_tracking_uri() -> str:
    """Resolve tracking URI with safe local fallback for non-docker runs."""
    configured_uri = os.getenv("MLFLOW_TRACKING_URI")
    local_uri = _local_mlflow_uri()

    if not configured_uri:
        log.info(
            "MLflow: no MLFLOW_TRACKING_URI set, using local backend at %s", local_uri
        )
        return local_uri

    if _is_http_tracking_uri(configured_uri) and not _is_tracking_server_reachable(
        configured_uri
    ):
        log.warning(
            "MLflow server unreachable at %s, falling back to local backend at %s",
            configured_uri,
            local_uri,
        )
        return local_uri

    return configured_uri


def preprocess(data: pd.DataFrame = None):
    """
    Load the Iris dataset (or accept a DataFrame), split 80/20, and scale features.

    Returns:
        X_train, X_test, y_train, y_test
        scaler
        feature_names, target_names
    """
    if data is None:
        log.info("Loading Iris dataset...")
        iris = load_iris()
        data = pd.DataFrame(iris.data, columns=iris.feature_names)
        target = pd.Series(iris.target, name="species")
        target_names = list(iris.target_names)
    else:
        target = data.pop("species")
        target_names = CLASSES

    feature_names = list(data.columns)
    X = data.values
    y = target.values

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    log.info(
        "Preprocessed: train=%s, test=%s, features=%s",
        X_train.shape[0],
        X_test.shape[0],
        X_train.shape[1],
    )
    return X_train, X_test, y_train, y_test, scaler, feature_names, target_names


def train(X_train, y_train, log_mlflow: bool = True):
    """Train a RandomForestClassifier."""
    log.info(
        "Training RandomForest (n_estimators=%s, max_depth=%s)...",
        N_ESTIMATORS,
        MAX_DEPTH,
    )
    model = RandomForestClassifier(
        n_estimators=N_ESTIMATORS,
        max_depth=MAX_DEPTH,
        random_state=RANDOM_STATE,
    )
    model.fit(X_train, y_train)

    if log_mlflow:
        mlflow.log_param("n_estimators", N_ESTIMATORS)
        mlflow.log_param("max_depth", MAX_DEPTH)
        mlflow.log_param("test_size", TEST_SIZE)

    log.info("Training complete")
    return model


def evaluate(model, X_test, y_test, target_names=None, log_mlflow: bool = True):
    """Compute accuracy and full classification report."""
    if target_names is None:
        target_names = CLASSES

    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, target_names=target_names)

    log.info("Accuracy: %.4f", accuracy)
    log.info("\n%s", report)

    if log_mlflow:
        mlflow.log_metric("accuracy", accuracy)
        mlflow.log_metric(
            "precision", precision_score(y_test, y_pred, average="weighted")
        )
        mlflow.log_metric("recall", recall_score(y_test, y_pred, average="weighted"))
        mlflow.log_metric("f1_score", f1_score(y_test, y_pred, average="weighted"))

        report_path = _artifact_path("classification_report.txt")
        with open(report_path, "w", encoding="utf-8") as report_file:
            report_file.write(report)
        mlflow.log_artifact(report_path, artifact_path="reports")

        ConfusionMatrixDisplay.from_predictions(y_test, y_pred)
        plt.title("Confusion Matrix")
        confusion_path = _artifact_path("confusion_matrix.png")
        plt.savefig(confusion_path)
        plt.close()
        mlflow.log_artifact(confusion_path, artifact_path="plots")

    return accuracy, report


def predict(features: list) -> dict:
    """Run inference on a single sample using the saved model."""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model not found at {MODEL_PATH}. Run 'train' first.")

    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)

    X = np.array(features, dtype=float).reshape(1, -1)
    X_scaled = scaler.transform(X)

    pred_idx = model.predict(X_scaled)[0]
    probas = model.predict_proba(X_scaled)[0]

    result = {
        "species": CLASSES[pred_idx],
        "confidence": round(float(probas[pred_idx]), 4),
        "probabilities": {
            label: round(float(p), 4) for label, p in zip(CLASSES, probas)
        },
    }

    log.info(
        "Prediction -> %s (%.2f%% confidence)",
        result["species"],
        result["confidence"] * 100,
    )
    return result


def retrain():
    """Full retrain cycle: load data, preprocess, train, evaluate, and save."""
    log.info("=== Starting retrain cycle ===")

    mlflow.set_tracking_uri(_resolve_mlflow_tracking_uri())
    mlflow.set_experiment(EXPERIMENT)

    with mlflow.start_run():
        X_train, X_test, y_train, y_test, scaler, _, target_names = preprocess()
        model = train(X_train, y_train, log_mlflow=True)
        accuracy, _ = evaluate(model, X_test, y_test, target_names, log_mlflow=True)

        importances = model.feature_importances_
        plt.bar(range(len(importances)), importances)
        plt.title("Feature Importance")
        feature_importance_path = _artifact_path("feature_importance.png")
        plt.savefig(feature_importance_path)
        plt.close()
        mlflow.log_artifact(feature_importance_path, artifact_path="plots")

        joblib.dump(model, MODEL_PATH)
        joblib.dump(scaler, SCALER_PATH)
        log.info("Model saved -> %s", MODEL_PATH)
        log.info("Scaler saved -> %s", SCALER_PATH)

        mlflow.sklearn.log_model(model, "random_forest_model")
        mlflow.log_artifact(MODEL_PATH)
        mlflow.log_artifact(SCALER_PATH)

        run_id = mlflow.active_run().info.run_id
        log.info("MLflow run_id: %s", run_id)

    log.info("=== Retrain complete - accuracy: %.4f ===", accuracy)
    return accuracy


def _run_all():
    mlflow.set_tracking_uri(_resolve_mlflow_tracking_uri())
    mlflow.set_experiment(EXPERIMENT)
    with mlflow.start_run():
        X_train, X_test, y_train, y_test, scaler, _, target_names = preprocess()
        model = train(X_train, y_train)
        evaluate(model, X_test, y_test, target_names)
        joblib.dump(model, MODEL_PATH)
        joblib.dump(scaler, SCALER_PATH)
        mlflow.sklearn.log_model(model, "random_forest_model")
    log.info("Full pipeline done")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MLOps Iris Pipeline")
    parser.add_argument(
        "command",
        choices=["preprocess", "train", "evaluate", "predict", "retrain", "all"],
        help="Pipeline step to run",
    )
    parser.add_argument(
        "--features",
        type=str,
        default="5.1,3.5,1.4,0.2",
        help='Comma-separated features for predict, e.g. "5.1,3.5,1.4,0.2"',
    )
    args = parser.parse_args()

    if args.command == "all":
        _run_all()
    elif args.command == "preprocess":
        preprocess()
    elif args.command == "train":
        mlflow.set_tracking_uri(_resolve_mlflow_tracking_uri())
        mlflow.set_experiment(EXPERIMENT)
        with mlflow.start_run():
            X_tr, X_te, y_tr, y_te, scaler, _, _ = preprocess()
            model = train(X_tr, y_tr)
            joblib.dump(model, MODEL_PATH)
            joblib.dump(scaler, SCALER_PATH)
    elif args.command == "evaluate":
        X_tr, X_te, y_tr, y_te, _, _, target_names = preprocess()
        model = joblib.load(MODEL_PATH)
        evaluate(model, X_te, y_te, target_names, log_mlflow=False)
    elif args.command == "predict":
        feats = [float(value) for value in args.features.split(",")]
        result = predict(feats)
        print(json.dumps(result, indent=2))
    elif args.command == "retrain":
        retrain()
