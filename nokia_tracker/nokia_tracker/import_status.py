"""Czas ostatniego udanego przebiegu kursów i notowań (encja `last_ok`,
czytana przez monitor nocnych importów w HA).

Trzymany w tabeli `settings` poza SETTINGS_TYPES, więc przeżywa restart i nie
trafia do UI ustawień.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone

_LAST_OK_KEY = "import_last_ok"


def record(conn: sqlite3.Connection, error: Exception | None = None,
           now: datetime | None = None) -> dict:
    """Zapisuje wynik przebiegu i zwraca wartości encji dla publishera. Po
    błędzie czas ostatniego sukcesu zostaje; z błędu tylko typ (treść bywa
    długa i zawiera adresy zapytań)."""
    attempt = (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")
    if error is None:
        conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (_LAST_OK_KEY, attempt))
        conn.commit()
    row = conn.execute("SELECT value FROM settings WHERE key = ?", (_LAST_OK_KEY,)).fetchone()
    return {
        "last_ok": row["value"] if row else None,
        "last_ok_attrs": {
            "last_attempt": attempt,
            "last_error": type(error).__name__ if error else None,
        },
    }
