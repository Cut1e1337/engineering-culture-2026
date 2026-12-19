# Runbook

Що робити з сервісом бронювання аудиторій, коли його треба підняти, перевірити
або повернути до попередньої версії. Кожна дія це команда, яку можна
скопіювати.

## Як запустити

З образу останнього робочого релізу. `APP_ENV` обов'язковий, `INTERNAL_API_KEY`
потрібен лише для `/summary`:

```bash
docker run -d --name booking -p 8000:8000 \
  -e APP_ENV=prod \
  -e INTERNAL_API_KEY="$INTERNAL_API_KEY" \
  ghcr.io/cut1e1337/engineering-culture-2026:v0.1.1
```

Для розробки з коду:

```bash
cp .env.example .env   # впишіть APP_ENV=local
make run
```

## Як перевірити, що сервіс живий

```bash
curl -s http://127.0.0.1:8000/health
# {"status":"ok","version":"0.1.1"}
docker ps --filter name=booking --format '{{.Status}}'
```

Версія у відповіді `/health` має збігатися з тегом образу. Якщо контейнер у
стані `Exited`, причина в логах.

## Де логи

Сервіс пише в stdout, окремих файлів логів немає:

```bash
docker logs --tail 50 booking
docker logs -f booking   # стежити наживо
```

Локально під `make run` логи йдуть у той самий термінал. Рядок
`RuntimeError: Змінна оточення APP_ENV не задана` означає, що контейнер
запущено без `-e APP_ENV=...`.

## Як відкотити

Попередній реліз лежить у GHCR, тому відкат це запуск попереднього тега без
перезбирання:

```bash
docker rm -f booking
docker run -d --name booking -p 8000:8000 -e APP_ENV=prod \
  ghcr.io/cut1e1337/engineering-culture-2026:v0.1.0
curl -s http://127.0.0.1:8000/health
```

Як це вже робилось і скільки зайняло: [rollback.md](rollback.md). Список
версій: вкладка Releases і `CHANGELOG.md`.
