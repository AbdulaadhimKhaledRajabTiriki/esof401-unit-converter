import pytest
from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_convert_km_to_miles():
    response = client.get("/convert?value=10&from_unit=km&to_unit=miles")
    assert response.status_code == 200
    assert response.json()["result"] == pytest.approx(6.21371)


def test_unsupported_conversion():
    response = client.get("/convert?value=10&from_unit=km&to_unit=kg")
    assert response.status_code == 400