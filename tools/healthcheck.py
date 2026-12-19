#!/usr/bin/env python3
"""Перевірка живості сервісу для моніторингу і скриптів.

    python tools/healthcheck.py                         http://127.0.0.1:8000
    python tools/healthcheck.py http://127.0.0.1:8080

Код виходу 0, якщо GET /health відповів 200 і {"status": "ok"}. Будь-що інше,
включно з тим, що сервіс не відповідає, дає 1 і рядок з причиною в stderr.
Залежностей немає, тільки стандартна бібліотека.
"""

import json
import sys
import urllib.error
import urllib.request

TIMEOUT = 3.0


def main() -> int:
    base = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000").rstrip("/")
    url = base if base.endswith("/health") else f"{base}/health"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        print(f"нездоровий: {url} відповів {error.code}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
        print(f"недоступний: {url}: {error}", file=sys.stderr)
        return 1
    if payload.get("status") != "ok":
        print(f"нездоровий: {url} відповів {payload}", file=sys.stderr)
        return 1
    print(f"живий: версія {payload.get('version', '?')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
