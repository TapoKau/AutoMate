from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "AutoMate"
    assert response.json()["version"] == "0.1.0"

def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_get_modules():
    response = client.get("/api/v1/modules")

    assert response.status_code == 200
    assert "Document Extraction" in response.json()["modules"]
    assert "Financial Verification" in response.json()["modules"]
    assert len(response.json()["modules"]) == 7

def test_invalid_endpoint():
    response = client.get("/invalid-endpoint")

    assert response.status_code == 404

def test_invalid_http_method():
    response = client.post("/health")

    assert response.status_code == 405