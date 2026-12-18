from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from database import DatabaseSession, get_db
from llm_client import get_llm_client
from main import app


class FakeModels:
    async def generate_content(self, model, contents):
        return SimpleNamespace(text=f"Fake Gemini response to: {contents}")


class FakeAio:
    def __init__(self):
        self.models = FakeModels()


class FakeClient:
    def __init__(self):
        self.aio = FakeAio()


def override_llm_client():
    return FakeClient()


@pytest.fixture
def client():
    def override_get_db():
        db = DatabaseSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_llm_client] = override_llm_client
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
