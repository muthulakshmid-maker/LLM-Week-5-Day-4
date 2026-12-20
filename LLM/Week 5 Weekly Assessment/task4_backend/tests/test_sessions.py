from fastapi.testclient import TestClient

from task4_backend.app.config import API_KEY
from task4_backend.app.main import app

client = TestClient(app)

HEADERS = {"x-api-key": API_KEY}


def test_create_session():
    response = client.post(
        "/sessions",
        headers=HEADERS,
    )

    assert response.status_code == 201
    assert "session_id" in response.json()


def test_get_empty_session_messages():
    create_response = client.post(
        "/sessions",
        headers=HEADERS,
    )

    session_id = create_response.json()["session_id"]

    response = client.get(
        f"/sessions/{session_id}/messages",
        headers=HEADERS,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_get_unknown_session():
    response = client.get(
        "/sessions/unknown-session/messages",
        headers=HEADERS,
    )

    assert response.status_code == 404
    assert response.json()["success"] is False


def test_chat_message_length_validation():
    create_response = client.post(
        "/sessions",
        headers=HEADERS,
    )

    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/sessions/{session_id}/chat",
        headers=HEADERS,
        json={"message": "A" * 2001},
    )

    assert response.status_code == 422


def test_request_body_too_large():
    response = client.post(
        "/sessions",
        headers={
            **HEADERS,
            "Content-Length": str(3 * 1024 * 1024),
        },
        content=b"x",
    )

    assert response.status_code == 413
    assert response.json()["success"] is False
