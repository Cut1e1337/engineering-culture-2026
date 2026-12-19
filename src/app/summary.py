"""Текстове зведення записів для внутрішньої розсилки.

Ендпойнт службовий: його викликає скрипт розсилки, а не людина, тому він
закритий ключем у заголовку X-Internal-Key. Ключ приходить зі змінної
оточення INTERNAL_API_KEY і в коді не зберігається.
"""

import os
import secrets

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import PlainTextResponse
from jinja2 import Template

from app.storage import storage


def internal_api_key() -> str:
    """Ключ читається на кожен запит, щоб ротація не вимагала перезбирати образ."""
    return os.getenv("INTERNAL_API_KEY", "").strip()


TEMPLATE = Template(
    "Записів: {{ items | length }}\n"
    "{% for item in items %}"
    "#{{ item.id }} [{{ item.status.value }}] {{ item.title }}\n"
    "{% endfor %}"
)

router = APIRouter()


@router.get("/summary", response_class=PlainTextResponse)
def summary(x_internal_key: str = Header(default="")) -> str:
    """Зведення для розсилки. Без ключа не віддається."""
    expected = internal_api_key()
    # Без налаштованого ключа ендпойнт закритий для всіх: інакше порожній
    # заголовок збігався б з порожнім ключем. compare_digest порівнює за сталий
    # час, тому ключ не вгадується посимвольно за часом відповіді.
    if not expected or not secrets.compare_digest(
        x_internal_key.encode("utf-8"), expected.encode("utf-8")
    ):
        raise HTTPException(status_code=401, detail="Потрібен внутрішній ключ")
    return TEMPLATE.render(items=storage.list_all())
