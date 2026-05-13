import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from api import app

client = TestClient(app)

def test_health_check():
    """Test health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_list_models():
    """Test models list endpoint"""
    response = client.get("/models")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_predict_schema_error():
    """Test predict endpoint with invalid schema"""
    response = client.post(
        "/predict",
        json={"model_name": "non_existent", "features": {}}
    )
    assert response.status_code == 404
