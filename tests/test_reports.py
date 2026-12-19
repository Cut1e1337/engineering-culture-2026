import csv
import io

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def rows(text: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(text)))


def test_summary_counts_every_status():
    storage.clear()
    client.post("/items", json={"title": "Ауд. 101"})
    client.post("/items", json={"title": "Ауд. 102"})
    client.post("/items", json={"title": "Ауд. 103", "status": "done"})

    assert client.get("/reports/summary").json() == {"new": 2, "in_progress": 0, "done": 1}


def test_export_has_header_and_every_booking_with_csv_content_type():
    storage.clear()
    client.post("/items", json={"title": "Ауд. 215", "description": "Захист курсових"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    table = rows(response.text)
    assert table[0] == ["id", "title", "description", "status", "created_at"]
    assert table[1][1:4] == ["Ауд. 215", "Захист курсових", "new"]


def test_comma_and_quotes_in_title_do_not_break_the_file():
    storage.clear()
    title = 'Ауд. 215, "велика" зала'
    client.post("/items", json={"title": title})

    table = rows(client.get("/reports/export.csv").text)

    assert len(table) == 2
    assert len(table[1]) == 5
    assert table[1][1] == title


def test_export_respects_status_filter():
    storage.clear()
    client.post("/items", json={"title": "Ауд. 101"})
    client.post("/items", json={"title": "Ауд. 102", "status": "done"})

    table = rows(client.get("/reports/export.csv", params={"status": "done"}).text)

    assert [row[1] for row in table[1:]] == ["Ауд. 102"]


def test_filename_cannot_point_outside(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    client.post("/items", json={"title": "Ауд. 101"})

    for bad in ("../escape.csv", "/tmp/escape.csv", "a/b.csv", "report.txt"):
        assert client.get("/reports/export.csv", params={"filename": bad}).status_code == 422
    ok = client.get("/reports/export.csv", params={"filename": "zvit-2026.csv"})

    assert ok.headers["content-disposition"] == 'attachment; filename="zvit-2026.csv"'
    assert list(tmp_path.parent.glob("escape.csv")) == []
    assert list(tmp_path.iterdir()) == []
