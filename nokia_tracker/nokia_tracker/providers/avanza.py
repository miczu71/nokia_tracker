"""Avanza stock-guide API — dodatkowe, niezależne źródło ŻYWEJ ceny dla
instrumentu głównego (BLUEPRINT §1, decyzja użytkownika po zdiagnozowanym
bugu zamrożenia price_eur w 0.1.0, patrz CHANGELOG 0.1.1).

Publiczne API, bez klucza: `https://www.avanza.se/_api/stock-guide/{orderbookId}/quote`
(płaski JSON: last/highest/lowest/closing/change/updated…). Tego samego adresu
używa pyavanza od v0.9.0. Poprzedni `_api/market-guide/stock/{id}` zwraca
404 od grudnia 2026, a starszy `_mobile/market/stock/{id}` zwraca samą
aplikację SPA (HTML). Zweryfikowane na żywo 2026-12-11 dla orderbookId
Nokii (52784) — kształt w tests/fixtures/avanza_quote_nokia.json.

Rola ograniczona do ŻYWEJ CENY (quotes.py::refresh_live_price()) — to NIE
jest QuoteProvider z historią OHLC do backfillu/wskaźników, tylko bieżący
punkt. Historia i benchmarki (Ericsson/OMXH25/EURUSD) zostają wyłącznie na
Yahoo.

Świadome odstępstwo od stylu providers/finnhub.py: `fetch_quote()` NIGDY
nie podnosi wyjątku, nawet przy nieoczekiwanym kodzie HTTP — tylko loguje
ostrzeżenie i zwraca None. Finnhub ma udokumentowane, stabilne API;
Avanza `_api` jest całkowicie nieoficjalne i może zmienić kształt bez
zapowiedzi, a to źródło jest opcjonalne/dodatkowe — jego awaria nie może
ubić reszty publish_sensors() (patrz main.py, gdzie wywołanie i tak jest
dodatkowo owinięte we własny try/except dla pewności)."""
from __future__ import annotations

import json
import logging
import sqlite3

import requests

from .. import cache, ratelimit

logger = logging.getLogger(__name__)

_URL = "https://www.avanza.se/_api/stock-guide/{orderbook_id}/quote"
_USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"


def fetch_quote(conn: sqlite3.Connection, orderbook_id: str,
                cache_ttl_seconds: int = 300) -> dict | None:
    """Zwraca {'price','high','low','prev_close','updated_ms'} albo None —
    brak orderbook_id, błąd sieci/HTTP albo nieoczekiwany kształt odpowiedzi
    nigdy nie podnoszą wyjątku, bo provider jest opcjonalny/dodatkowy."""
    if not orderbook_id:
        return None

    url = _URL.format(orderbook_id=orderbook_id)
    cached = cache.get(conn, url, cache_ttl_seconds)
    if cached is not None:
        return _parse(json.loads(cached))

    def _do_request():
        return requests.get(url, headers={"User-Agent": _USER_AGENT,
                                          "Accept": "application/json"}, timeout=15)

    resp = ratelimit.backoff_retry(_do_request, provider="avanza")
    if resp is None:
        return None
    if resp.status_code != 200:
        logger.warning("Avanza %s: HTTP %s", orderbook_id, resp.status_code)
        return None

    cache.set(conn, url, resp.text)
    return _parse(resp.json())


def _parse(data: dict) -> dict | None:
    price = data.get("last")
    if price is None:
        return None
    return {
        "price": float(price),
        "high": data.get("highest"),
        "low": data.get("lowest"),
        "prev_close": data.get("closing"),
        "updated_ms": data.get("updated"),
    }
