"""Інтеграційні тести: запит іде через HTTP-шар сервісу до сховища і назад."""

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_status_filter_and_newest_first_sort_work_together():
    storage.clear()
    first = client.post("/items", json={"title": "Ауд. 101, пн 08:30"}).json()
    client.post("/items", json={"title": "Ауд. 102, пн 10:00", "status": "done"})
    third = client.post("/items", json={"title": "Ауд. 103, пн 11:40"}).json()
    # Записи створюються швидше, ніж змінюється годинник, тому розводимо час явно.
    storage.get(third["id"]).created_at = datetime.now(UTC) + timedelta(minutes=1)

    response = client.get("/items", params={"status": "new", "sort": "-created_at"})

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [third["id"], first["id"]]


def test_created_booking_is_readable_and_unknown_one_gives_404():
    storage.clear()
    created = client.post(
        "/items",
        json={"title": "Ауд. 215, ср 13:00", "description": "Консультація КН-42"},
    )

    assert created.status_code == 201
    booking = client.get(f"/items/{created.json()['id']}").json()
    assert booking["description"] == "Консультація КН-42"
    assert booking["status"] == "new"
    assert client.get("/items/999").status_code == 404
