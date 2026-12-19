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
python tools/healthcheck.py http://127.0.0.1:8000   # код виходу 0, якщо живий
curl -s http://127.0.0.1:8000/metrics
# {"requests_total":590,"errors_total":0,"responses_by_status":{...},"duration_ms_p95":1.27,...}
docker ps --filter name=booking --format '{{.Status}}'
```

`errors_total` рахує відповіді 5xx. Цілі і бюджет помилок: [slo.md](slo.md).

Версія у відповіді `/health` має збігатися з тегом образу. Якщо контейнер у
стані `Exited`, причина в логах.

## Де логи

Сервіс пише в stdout, окремих файлів логів немає. Кожен рядок це JSON з
полями `ts`, `level`, `event`, а для запитів ще `request_id`, `method`, `path`,
`status`, `duration_ms`. 4xx пишуться рівнем `warning`, 5xx рівнем `error`.

```bash
docker logs --tail 50 booking
docker logs -f booking                                   # стежити наживо
docker logs booking | grep '"level": "error"'            # тільки падіння
docker logs booking | grep '"request_id": "abc123"'      # один запит
```

`request_id` повертається клієнту в заголовку `X-Request-ID`: за ним рядок
скарги користувача знаходиться в лозі.

Локально під `make run` логи йдуть у той самий термінал. Рядок
`RuntimeError: Змінна оточення APP_ENV не задана` означає, що контейнер
запущено без `-e APP_ENV=...`.

## Що робити, коли сервіс віддає 500

Ознака: у `/metrics` росте `errors_total`, у лозі рядки `"level": "error"`.
Кожна 500 пишеться двома рядками: `unhandled_exception` з типом винятку і
місцем у коді (`where`) і звичайний рядок `request` з тим самим `request_id`.

```bash
curl -s http://127.0.0.1:8000/metrics                     # скільки 500 і відколи росте
docker logs booking | grep '"event": "unhandled_exception"' | tail -5
docker logs booking | grep '"event": "unhandled_exception"' | grep -o '"where": "[^"]*"' | sort | uniq -c
```

Далі:

1. Якщо всі падіння в одному місці і воно з'явилось в останньому релізі,
   спершу відкат (розділ нижче), потім розбір.
2. Якщо падіння почались через якийсь час після старту, а не одразу,
   підозрюйте стан, що накопичується в пам'яті (вікна, кеші). Перезапуск
   контейнера тимчасово допоможе, але це не виправлення.
3. Після виправлення дайте навантаження довше за найдовший таймер у коді і
   переконайтесь, що `errors_total` не росте:

```bash
python tools/load.py --url http://127.0.0.1:8000 --seconds 150
curl -s http://127.0.0.1:8000/metrics
```

Приклад такого розбору: [postmortems/2026-12-19-list-window-500.md](postmortems/2026-12-19-list-window-500.md).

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
