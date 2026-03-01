import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint returns API info."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "CampusShield AI API"
    assert data["status"] == "active"
    assert "version" in data


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_openapi_docs():
    """Test OpenAPI documentation is available."""
    response = client.get("/api/v1/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert "paths" in data
    assert data["info"]["title"] == "CampusShield AI"


def test_scan_requires_auth():
    """Test phishing scan requires authentication."""
    message = {
        "message_text": "Test message"
    }
    response = client.post("/api/v1/phishing/scan", json=message)
    assert response.status_code == 401


def test_privacy_requires_auth():
    """Test privacy analysis requires authentication."""
    request = {
        "html_content": "<form><input name='test'></form>",
        "form_purpose": "test"
    }
    response = client.post("/api/v1/privacy/analyze-form", json=request)
    assert response.status_code == 401


def test_dashboard_requires_auth():
    """Test dashboard stats require authentication."""
    response = client.get("/api/v1/dashboard/stats")
    assert response.status_code == 401


def test_register_endpoint_exists():
    """Test register endpoint exists and accepts POST."""
    # This will fail due to DB connection, but endpoint should exist
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    # 500 is expected without DB, but not 404
    assert response.status_code != 404


def test_login_endpoint_exists():
    """Test login endpoint exists and accepts POST."""
    response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    # 500 is expected without DB, but not 404
    assert response.status_code != 404
