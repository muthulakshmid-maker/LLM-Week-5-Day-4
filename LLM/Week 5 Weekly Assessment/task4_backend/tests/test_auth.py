from fastapi.testclient import TestClient

from task4_backend.app.config import API_KEY
from task4_backend.app.main import app

client = TestClient(app)


def test_missing_api_key():
    response = client.post("/sessions")

    assert response.status_code == 401
    assert response.json()["success"] is False


def test_invalid_api_key():
    response = client.post(
        "/sessions",
        headers={"x-api-key": "wrong-key"},
    )

    assert response.status_code == 403
    assert response.json()["success"] is False


def test_valid_api_key():
    response = client.post(
        "/sessions",
        headers={"x-api-key": API_KEY},
    )

    assert response.status_code == 201
    assert "session_id" in response.json()
