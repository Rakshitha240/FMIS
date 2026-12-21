"""Smoke tests for the API entry points."""

from app import __version__
from app.config import settings


def test_health_check(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": settings.app_name,
    }


def test_root_returns_api_metadata(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "FMIS API", "docs": "/docs"}


def test_openapi_schema_is_available(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert schema["info"]["version"] == __version__
    assert "/api/products" in schema["paths"]
    assert "/api/auth/login" in schema["paths"]
