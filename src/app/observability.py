"""Спостережуваність: структуровані логи, request_id і лічильники.

Кожен рядок логу це один JSON-об'єкт у stdout, тому його читає і людина в
`docker logs`, і будь-який збирач логів без парсерів. Middleware дає кожному
запиту `request_id`, міряє тривалість, пише рядок про запит і оновлює
лічильники, які віддає `GET /metrics`.
"""

import json
import sys
import threading
import time
import traceback
import uuid
from collections import Counter
from datetime import UTC, datetime

from fastapi import Request
from fastapi.responses import JSONResponse

LEVELS = {"debug": 10, "info": 20, "warning": 30, "error": 40}
REQUEST_ID_HEADER = "X-Request-ID"
MAX_DURATIONS = 10_000


def log(level: str, event: str, **fields) -> None:
    """Один рядок JSON у stdout. Тіло запиту сюди не потрапляє ніколи."""
    record = {"ts": datetime.now(UTC).isoformat(), "level": level, "event": event, **fields}
    sys.stdout.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
    sys.stdout.flush()


def level_for(status: int) -> str:
    if status >= 500:
        return "error"
    if status >= 400:
        return "warning"
    return "info"


def crash_site(error: BaseException) -> str:
    """Файл, рядок і функція, де виняток виник: останній кадр трасування.

    Повний traceback у JSON-рядку нечитабельний, а тип винятку без місця не
    каже, куди дивитись. Одного кадру досить, щоб відкрити потрібний рядок.
    """
    frames = traceback.extract_tb(error.__traceback__)
    if not frames:
        return "невідомо"
    last = frames[-1]
    return f"{last.filename.replace(chr(92), '/').split('/src/')[-1]}:{last.lineno} in {last.name}"


class Metrics:
    """Лічильники з моменту старту процесу. Живуть у пам'яті, як і дані."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self.requests_total = 0
            self.errors_total = 0
            self.by_status: Counter[str] = Counter()
            self.durations: list[float] = []

    def observe(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self.requests_total += 1
            if status >= 500:
                self.errors_total += 1
            self.by_status[str(status)] += 1
            self.durations.append(duration_ms)
            if len(self.durations) > MAX_DURATIONS:
                del self.durations[: len(self.durations) - MAX_DURATIONS]

    @staticmethod
    def _percentile(values: list[float], share: float) -> float:
        if not values:
            return 0.0
        ordered = sorted(values)
        index = min(len(ordered) - 1, max(0, round(share * len(ordered)) - 1))
        return round(ordered[index], 2)

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "requests_total": self.requests_total,
                "errors_total": self.errors_total,
                "responses_by_status": dict(sorted(self.by_status.items())),
                "duration_ms_p50": self._percentile(self.durations, 0.50),
                "duration_ms_p95": self._percentile(self.durations, 0.95),
            }


metrics = Metrics()


async def observe_requests(request: Request, call_next):
    """Middleware: request_id, тривалість, рядок логу і лічильники на кожен запит.

    Виняток з ендпойнта ловиться тут, а не губиться: інакше падіння не
    потрапило б ні в лог, ні в errors_total, і доступність виглядала б
    стовідсотковою.
    """
    request_id = request.headers.get(REQUEST_ID_HEADER) or uuid.uuid4().hex
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as error:  # noqa: BLE001 - будь-яке падіння це 500 і рядок error
        status = 500
        response = JSONResponse({"detail": "Внутрішня помилка сервісу"}, status_code=status)
        log(
            "error",
            "unhandled_exception",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            error=type(error).__name__,
            message=str(error),
            where=crash_site(error),
        )
    else:
        status = response.status_code
    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    metrics.observe(status, duration_ms)
    response.headers[REQUEST_ID_HEADER] = request_id
    log(
        level_for(status),
        "request",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status=status,
        duration_ms=duration_ms,
    )
    return response
