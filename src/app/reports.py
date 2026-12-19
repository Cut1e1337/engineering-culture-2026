"""Звіти за бронюваннями: зведення за статусами і експорт у CSV."""

import csv
import io
from collections import Counter

from fastapi import APIRouter, Query, Response

from app.models import Item, ItemStatus
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "description", "status", "created_at")
# Ім'я файла тільки для заголовка Content-Disposition, на диск нічого не пишеться.
SAFE_FILENAME = r"^[\w.-]{1,64}\.csv$"


def _as_row(item: Item) -> list[str]:
    return [
        str(item.id),
        item.title,
        item.description,
        item.status.value,
        item.created_at.isoformat(),
    ]


def build_csv(items: list[Item]) -> str:
    """CSV з рядком заголовків і рядком на бронювання. Коми, лапки і переноси
    в тексті екранує модуль csv."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for item in items:
        writer.writerow(_as_row(item))
    return buffer.getvalue()


@router.get("/summary")
def summary() -> dict[str, int]:
    """Кількість бронювань у кожному статусі, нульові теж."""
    counts = Counter(item.status.value for item in storage.list_all())
    return {status.value: counts.get(status.value, 0) for status in ItemStatus}


@router.get("/export.csv")
def export_csv(
    status: ItemStatus | None = None,
    filename: str = Query("bookings.csv", pattern=SAFE_FILENAME),
) -> Response:
    """Бронювання у CSV для звіту. Нічого не зберігає на сервері."""
    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    return Response(
        content=build_csv(items),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
