# Образ сервісу бронювання аудиторій.
#
# Залежності ставляться окремим шаром до копіювання коду: зміна в src/ не
# перезбирає шар із залежностями. Конфігурація приходить зі змінних оточення
# (docker run -e ...), файл .env в образ не потрапляє, дивіться .dockerignore.

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0 \
    APP_PORT=8000

WORKDIR /app

COPY pyproject.toml ./
RUN python -c "import tomllib; print('\n'.join(tomllib.load(open('pyproject.toml', 'rb'))['project']['dependencies']))" > /tmp/requirements.txt \
    && pip install --no-cache-dir -r /tmp/requirements.txt \
    && rm /tmp/requirements.txt

RUN useradd --create-home --uid 10001 app

COPY src/ ./src/

USER app

EXPOSE 8000

CMD ["python", "-m", "app"]
