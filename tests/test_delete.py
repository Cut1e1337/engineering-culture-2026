from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_deleted_booking_disappears_from_list():
    storage.clear()
    keep = client.post("/items", json={"title": "Ауд. 101, вт 08:30"}).json()
    gone = client.post("/items", json={"title": "Ауд. 215, пн 10:00"}).json()

    response = client.delete(f"/items/{gone['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert [item["id"] for item in client.get("/items").json()] == [keep["id"]]


def test_deleting_same_booking_twice_gives_404():
    storage.clear()
    booking = client.post("/items", json={"title": "Ауд. 302, ср 13:00"}).json()

    assert client.delete(f"/items/{booking['id']}").status_code == 204
    assert client.delete(f"/items/{booking['id']}").status_code == 404


def test_deleting_unknown_booking_gives_404():
    storage.clear()

    assert client.delete("/items/999").status_code == 404
