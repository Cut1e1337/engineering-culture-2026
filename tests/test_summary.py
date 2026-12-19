import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)

TEST_KEY = "test-key"


@pytest.fixture(autouse=True)
def internal_key(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", TEST_KEY)


def test_summary_without_key_is_rejected():
    assert client.get("/summary").status_code == 401


def test_summary_with_wrong_key_is_rejected():
    assert client.get("/summary", headers={"X-Internal-Key": "wrong"}).status_code == 401


def test_summary_lists_items():
    storage.clear()
    client.post("/items", json={"title": "Перший запис"})

    response = client.get("/summary", headers={"X-Internal-Key": TEST_KEY})

    assert response.status_code == 200
    assert "Записів: 1" in response.text
    assert "Перший запис" in response.text
