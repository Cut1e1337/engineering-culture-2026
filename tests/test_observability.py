import json

from fastapi.testclient import TestClient

from app.main import app
from app.observability import metrics
from app.storage import storage

client = TestClient(app)


def lines_of(captured: str) -> list[dict]:
    return [json.loads(line) for line in captured.splitlines() if line.startswith("{")]


def request_lines(captured: str) -> list[dict]:
    return [row for row in lines_of(captured) if row.get("event") == "request"]


def test_each_request_is_one_json_line_with_request_id(capsys):
    storage.clear()
    capsys.readouterr()

    response = client.get("/items")

    rows = request_lines(capsys.readouterr().out)
    assert len(rows) == 1
    row = rows[0]
    assert row["status"] == 200 and row["level"] == "info"
    assert row["request_id"] == response.headers["X-Request-ID"]
    assert {"ts", "method", "path", "duration_ms"} <= set(row)


def test_incoming_request_id_is_kept():
    response = client.get("/health", headers={"X-Request-ID": "abc-123"})

    assert response.headers["X-Request-ID"] == "abc-123"


def test_client_errors_are_logged_as_warning(capsys):
    capsys.readouterr()

    client.get("/items/987654")

    rows = request_lines(capsys.readouterr().out)
    assert rows[-1]["status"] == 404
    assert rows[-1]["level"] == "warning"


def test_metrics_count_requests_and_statuses():
    metrics.reset()
    client.get("/items")
    client.get("/items/987654")
    client.post("/items", json={"title": ""})

    snapshot = client.get("/metrics").json()

    assert snapshot["requests_total"] == 3
    assert snapshot["errors_total"] == 0
    assert snapshot["responses_by_status"] == {"200": 1, "404": 1, "422": 1}
    assert "duration_ms_p95" in snapshot


def test_crash_inside_endpoint_is_logged_and_counted(capsys):
    def boom():
        raise RuntimeError("тестове падіння")

    app.add_api_route("/test-crash", boom)
    try:
        metrics.reset()
        capsys.readouterr()

        response = client.get("/test-crash")

        assert response.status_code == 500
        captured = capsys.readouterr().out
        rows = request_lines(captured)
        assert rows[-1]["status"] == 500 and rows[-1]["level"] == "error"
        crash = [r for r in lines_of(captured) if r.get("event") == "unhandled_exception"][-1]
        assert crash["error"] == "RuntimeError"
        assert "test_observability.py" in crash["where"] and "in boom" in crash["where"]
        assert metrics.snapshot()["errors_total"] == 1
    finally:
        app.router.routes[:] = [
            r for r in app.router.routes if getattr(r, "path", None) != "/test-crash"
        ]
