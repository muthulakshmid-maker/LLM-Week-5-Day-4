from config import USER1_API_KEY


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_missing_api_key(client):
    response = client.get("/sessions/session123")

    assert response.status_code == 401


def test_invalid_api_key(client):
    response = client.get(
        "/sessions/session123",
        headers={"x-api-key": "wrong-key"},
    )

    assert response.status_code == 403


def test_valid_api_key(client):
    response = client.get(
        "/sessions/session123",
        headers={"x-api-key": USER1_API_KEY},
    )

    assert response.status_code == 200
    assert response.json()["authenticated_user"] == "Arun"


def test_invalid_session(client):
    response = client.get(
        "/sessions/unknown-session",
        headers={"x-api-key": USER1_API_KEY},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Session not found"


def test_chat_success(client):
    response = client.post(
        "/chat",
        headers={"x-api-key": USER1_API_KEY},
        json={"message": "Hello Gemini"},
    )

    assert response.status_code == 200

    data = response.json()
    assert data["message"] == "Hello Gemini"
    assert data["response"] == "Fake Gemini response to: Hello Gemini"
    assert data["model"] == "gemini-3.5-flash-lite"
    assert data["user"] == "Arun"


def test_chat_message_too_long(client):
    response = client.post(
        "/chat",
        headers={"x-api-key": USER1_API_KEY},
        json={"message": "A" * 1001},
    )

    assert response.status_code == 413


def test_error_handler(client):
    response = client.get("/this-route-does-not-exist")

    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/json")
    assert "detail" in response.json()
