"""HTTP-шар сервісу: бронювання, перевірка живості і лічильники."""

from fastapi import FastAPI, HTTPException, Response

from app import __version__
from app.archive import window
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.observability import log, metrics, observe_requests
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

log("info", "startup", app=settings.app_name, env=settings.app_env, version=__version__)
app.middleware("http")(observe_requests)
app.include_router(summary_router)
app.include_router(reports_router)


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def read_metrics() -> dict:
    """Лічильники запитів з моменту старту: кількість, помилки, коди, p95."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(status: ItemStatus | None = None, sort: str = "created_at") -> list[Item]:
    items = storage.list_all()
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    if status is not None:
        items = [item for item in items if item.status == status]
    average = window.observe(len(items))
    if average is not None:
        log("info", "list_window", average_items=average)
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    log("info", "booking_created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Бронювання не знайдено")
    return Response(status_code=204)
