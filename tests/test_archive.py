"""Регресія інциденту 2026-12-19: після першої ротації вікна кожне третє
звернення до списку падало з ZeroDivisionError і давало 500."""

from fastapi.testclient import TestClient

from app import archive
from app.archive import WINDOW_SECONDS, RecentWindow
from app.main import app
from app.storage import storage


def test_average_is_returned_every_third_call():
    window = RecentWindow()

    assert window.observe(2) is None
    assert window.observe(4) is None
    assert window.observe(100) == 3


def test_window_keeps_working_after_rotation():
    window = RecentWindow()
    window._started -= WINDOW_SECONDS + 1

    results = [window.observe(5) for _ in range(9)]

    assert results == [None, None, 5, None, None, 5, None, None, 5]


def test_list_endpoint_survives_old_window(monkeypatch):
    stale = RecentWindow()
    stale._started -= 10 * WINDOW_SECONDS
    monkeypatch.setattr(archive, "window", stale)
    monkeypatch.setattr("app.main.window", stale)
    storage.clear()
    client = TestClient(app, raise_server_exceptions=False)

    codes = [client.get("/items").status_code for _ in range(9)]

    assert codes == [200] * 9
