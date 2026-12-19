# Changelog

Усі помітні зміни сервісу бронювання аудиторій. Формат
[Keep a Changelog](https://keepachangelog.com/uk/1.1.0/), версії за
[Semantic Versioning](https://semver.org/lang/uk/).

## [Unreleased]

### Added

- Структуровані JSON-логи з `request_id`, заголовок `X-Request-ID` і `GET /metrics` з лічильниками запитів, помилок і p95.
- Середній розмір списку з вікна останніх звернень у лозі (`list_window`).
- Службовий ендпойнт `GET /summary` з текстовим зведенням бронювань для розсилки, закритий ключем `X-Internal-Key`.

### Fixed

- `GET /items` віддавав 500 на кожен третій запит через 90 секунд після старту: вікно останніх звернень очищалось на кожному виклику після першої ротації.
- Рядок `unhandled_exception` у лозі тепер містить місце в коді, де виник виняток.

### Security

- Ключ `/summary` читається зі змінної оточення `INTERNAL_API_KEY`, а не з коду. Ключ, що потрапив в історію, відкликаний.
- Jinja2 оновлено з 3.1.5 до 3.1.6 через CVE-2025-27516 (GHSA-cpwx-vrp4-4pq7).

## [0.1.1] - 2026-12-19

### Changed

- `APP_ENV` більше не має значення за замовчуванням: без цієї змінної сервіс не стартує і пише, чого йому бракує. Раніше сервіс тихо піднімався як `local` там, де мав бути `prod`.

## [0.1.0] - 2026-12-19

### Added

- Бронювання аудиторій: подати заявку `POST /items`, переглянути список `GET /items` і одне бронювання `GET /items/{id}`.
- Фільтр списку за статусом `?status=` і сортування за датою створення `?sort=created_at` або `?sort=-created_at`.
- Видалення помилкового бронювання `DELETE /items/{id}`.
- Docker-образ сервісу в `ghcr.io` і реліз за тегом.

### Changed

- Розрахунок вартості в `legacy/pricing.py` розбитий на кроки з названими константами, поведінка не змінилась.

[Unreleased]: https://github.com/Cut1e1337/engineering-culture-2026/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/Cut1e1337/engineering-culture-2026/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/Cut1e1337/engineering-culture-2026/releases/tag/v0.1.0
