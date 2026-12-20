from fastapi.testclient import TestClient

from task4_backend.app.config import API_KEY
from task4_backend.app.main import app, llm_service

client = TestClient(app)

HEADERS = {"x-api-key": API_KEY}


async def mock_generate_response(messages: list[dict]) -> str:
    return "Hello! I am your Gemini assistant."


def test_chat_success(monkeypatch):
    monkeypatch.setattr(
        llm_service,
        "generate_response",
        mock_generate_response,
    )

    create_response = client.post(
        "/sessions",
        headers=HEADERS,
    )

    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/sessions/{session_id}/chat",
        headers=HEADERS,
        json={"message": "Hello"},
    )

    assert response.status_code == 200
    assert response.json()["assistant_message"] == (
        "Hello! I am your Gemini assistant."
    )


def test_chat_unknown_session():
    response = client.post(
        "/sessions/unknown-session/chat",
        headers=HEADERS,
        json={"message": "Hello"},
    )

    assert response.status_code == 404


def test_chat_empty_message():
    create_response = client.post(
        "/sessions",
        headers=HEADERS,
    )

    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/sessions/{session_id}/chat",
        headers=HEADERS,
        json={"message": ""},
    )

    assert response.status_code == 422


def test_chat_gemini_failure(monkeypatch):
    async def mock_failure(messages: list[dict]) -> str:
        raise RuntimeError("Simulated Gemini failure")

    monkeypatch.setattr(
        llm_service,
        "generate_response",
        mock_failure,
    )

    create_response = client.post(
        "/sessions",
        headers=HEADERS,
    )

    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/sessions/{session_id}/chat",
        headers=HEADERS,
        json={"message": "Hello"},
    )

    assert response.status_code == 502
    assert response.json()["success"] is False
