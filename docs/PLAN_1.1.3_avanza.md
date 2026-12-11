# Nokia Tracker 1.1.3 — provider Avanza na nowe API `stock-guide`

## Context
Avanza wyłączyła `/_api/market-guide/stock/{id}` (404 co 10 min w logu add-onu; cena idzie wtedy tylko z Yahoo).
Nowy endpoint `https://www.avanza.se/_api/stock-guide/{id}/quote` sprawdzony na żywo 11.12 → 200, płaski JSON
(`last`, `highest`, `lowest`, `closing`, `change`, `updated`, …) — te same nazwy pól, bez opakowania `quote`.
Cel: provider znów daje żywą cenę, wydanie 1.1.3.

## Repo / gałąź
`/config/addons/nokia_tracker` (miczu71/nokia_tracker), `main`, drzewo czyste, HEAD `085f2dd` (1.1.2).
Gitlinku w ha-config nie ruszam.

## Kroki (TDD)
1. **Fixture**: nowy `nokia_tracker/tests/fixtures/avanza_quote_nokia.json` = prawdziwa odpowiedź z 11.12
   (`curl -A Mozilla/5.0 .../stock-guide/52784/quote`). Stary `avanza_stock_nokia.json` usunąć (osierocony).
2. **Testy** `nokia_tracker/tests/test_avanza.py`: fixture → nowy plik, asercje na wartości z nowej odpowiedzi
   (price=last, high, low, prev_close=`closing`), test „brak last” na płaskim kształcie, docstring z datą 2026-12-11;
   dodać asercję, że żądany URL kończy się `/stock-guide/52784/quote`. Uruchomić → czerwone.
3. **Provider** `nokia_tracker/nokia_tracker/providers/avanza.py`:
   - `_URL = "https://www.avanza.se/_api/stock-guide/{orderbook_id}/quote"`
   - `_parse`: pola z poziomu głównego; `prev_close` = `closing` (pole wprost od Avanzy, równe `last - change`).
   - docstring: nowy endpoint, wzmianka że `market-guide` padł (404 od ~12.2026), weryfikacja 2026-12-11.
   Cache jest po URL — stary wpis nie zostanie użyty. Testy → zielone.
4. Pełny pytest: `cd nokia_tracker && python -m pytest -q --basetemp=/dev/shm/nt-pytest` (potem `rm -rf` tego katalogu).
5. `simplify` → `code-review` (repo + `085f2dd..HEAD`).
6. **Wydanie** (skill `release`): `config.yaml` version 1.1.3, wpis `CHANGELOG.md` („Żywa cena z Avanzy znów działa —
   nowy adres API”), commit + push, tag/release v1.1.3 opublikowany (nie draft), aktualizacja przez Supervisor.

## Weryfikacja na żywo
- `ha_manage_app(check_updates)` / `update.nokia_tracker_update` → 1.1.3 zainstalowana.
- Log add-onu po ≥1 cyklu (10 min): brak `Avanza 52784: HTTP 404`.
- `sensor.nokia_tracker_price_eur` ≈ `last` z `stock-guide/52784/quote` (źródło `avanza`).

## Rollback
Supervisor: reinstalacja 1.1.2 (zmiana dotyczy tylko opcjonalnego providera; przy błędzie i tak zwraca None → Yahoo).
