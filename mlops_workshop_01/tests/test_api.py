"""
tests/test_api.py
Unit tests for the FastAPI REST endpoints (api.py).
"""

import os
import sys

import joblib

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import MODEL_DIR, MODEL_PATH, SCALER_PATH, preprocess, train  # noqa: E402

os.makedirs(MODEL_DIR, exist_ok=True)


def _ensure_model():
    """Train and save a model if one does not exist."""
    if not os.path.exists(MODEL_PATH) or not os.path.exists(SCALER_PATH):
        X_tr, _, y_tr, _, scaler, _, _ = preprocess()
        model = train(X_tr, y_tr, log_mlflow=False)
        joblib.dump(model, MODEL_PATH)
        joblib.dump(scaler, SCALER_PATH)


_ensure_model()

from fastapi.testclient import TestClient  # noqa: E402

from api import app  # noqa: E402

client = TestClient(app)


class TestHealth:
    def test_health_status_ok(self):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_model_ready(self):
        response = client.get("/health")
        data = response.json()
        assert "status" in data
        assert "model_ready" in data
        assert data["status"] == "ok"

    def test_health_model_ready_true_when_model_exists(self):
        response = client.get("/health")
        assert response.json()["model_ready"] is True


class TestModelInfo:
    def test_model_info_returns_200(self):
        response = client.get("/model/info")
        assert response.status_code == 200

    def test_model_info_has_required_fields(self):
        data = client.get("/model/info").json()
        for field in ["model_type", "classes", "model_path", "scaler_path"]:
            assert field in data, f"Missing field: {field}"

    def test_model_info_classes(self):
        data = client.get("/model/info").json()
        assert set(data["classes"]) == {"setosa", "versicolor", "virginica"}

    def test_model_info_model_type(self):
        data = client.get("/model/info").json()
        assert "RandomForest" in data["model_type"]


class TestPredictSingle:
    SETOSA_PAYLOAD = {
        "sepal_length": 5.1,
        "sepal_width": 3.5,
        "petal_length": 1.4,
        "petal_width": 0.2,
    }

    VIRGINICA_PAYLOAD = {
        "sepal_length": 6.7,
        "sepal_width": 3.1,
        "petal_length": 5.6,
        "petal_width": 2.4,
    }

    def test_predict_returns_200(self):
        response = client.post("/predict", json=self.SETOSA_PAYLOAD)
        assert response.status_code == 200

    def test_predict_response_has_required_fields(self):
        data = client.post("/predict", json=self.SETOSA_PAYLOAD).json()
        assert "species" in data
        assert "confidence" in data
        assert "probabilities" in data

    def test_predict_setosa(self):
        data = client.post("/predict", json=self.SETOSA_PAYLOAD).json()
        assert data["species"] == "setosa"

    def test_predict_virginica(self):
        data = client.post("/predict", json=self.VIRGINICA_PAYLOAD).json()
        assert data["species"] == "virginica"

    def test_confidence_in_range(self):
        data = client.post("/predict", json=self.SETOSA_PAYLOAD).json()
        assert 0.0 <= data["confidence"] <= 1.0

    def test_probabilities_sum_to_one(self):
        data = client.post("/predict", json=self.SETOSA_PAYLOAD).json()
        total = sum(data["probabilities"].values())
        assert abs(total - 1.0) < 1e-5

    def test_predict_missing_field_returns_422(self):
        bad_payload = {"sepal_length": 5.1, "sepal_width": 3.5}
        response = client.post("/predict", json=bad_payload)
        assert response.status_code == 422

    def test_predict_invalid_type_returns_422(self):
        bad_payload = {**self.SETOSA_PAYLOAD, "sepal_length": "not-a-number"}
        response = client.post("/predict", json=bad_payload)
        assert response.status_code == 422

    def test_predict_empty_body_returns_422(self):
        response = client.post("/predict", json={})
        assert response.status_code == 422


class TestPredictBatch:
    BATCH_PAYLOAD = {
        "samples": [
            {"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},
            {"sepal_length": 6.7, "sepal_width": 3.1, "petal_length": 5.6, "petal_width": 2.4},
            {"sepal_length": 6.0, "sepal_width": 2.9, "petal_length": 4.5, "petal_width": 1.5},
        ]
    }

    def test_batch_returns_200(self):
        response = client.post("/predict/batch", json=self.BATCH_PAYLOAD)
        assert response.status_code == 200

    def test_batch_returns_correct_count(self):
        data = client.post("/predict/batch", json=self.BATCH_PAYLOAD).json()
        assert len(data) == 3

    def test_batch_each_result_has_species(self):
        data = client.post("/predict/batch", json=self.BATCH_PAYLOAD).json()
        for item in data:
            assert "species" in item
            assert item["species"] in ["setosa", "versicolor", "virginica"]

    def test_batch_single_sample_works(self):
        payload = {
            "samples": [
                {
                    "sepal_length": 5.1,
                    "sepal_width": 3.5,
                    "petal_length": 1.4,
                    "petal_width": 0.2,
                }
            ]
        }
        data = client.post("/predict/batch", json=payload).json()
        assert len(data) == 1
