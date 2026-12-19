# Nokia Tracker 1.2.1 — alerty bez powtórek i tylko w sesji

## Context
Powiadomienie „Kurs wyszedł poza przedział prognozy” (7.696 EUR, [6.78, 7.12]) przychodzi co 2 h,
także w nocy (01:08, 03:08). Przyczyna w `nokia_tracker/nokia_tracker/alerts.py`:
`check_and_fire()` ma tylko cooldown `alert_min_interval_minutes` (120 min), bez porównania z poprzednim
powiadomieniem i bez sprawdzania sesji giełdowej. Po zamknięciu kurs stoi, a warunek jest ciągle spełniony,
więc alert wraca co 2 h. Ten sam problem mają `price_move_pct` i `divergence` (dzienna zmiana zamrożona po sesji).
Cel: powiadomienie tylko w sesji (10:00–18:30 Helsinki, dni robocze) i tylko gdy wartości różnią się od ostatniego
powiadomienia tego rodzaju.

## Zmiana (repo `/config/addons/nokia_tracker`, gałąź `main`)
`nokia_tracker/nokia_tracker/alerts.py`:
1. `_MARKET_KINDS = {"price_move_pct", "price_breaks_forecast", "divergence"}` — alerty zależne od kursu.
2. W `check_and_fire()` dla tych rodzajów:
   - pomijam, gdy `market.is_session_open()` zwraca False (istniejący helper `nokia_tracker/market.py:22`);
   - pomijam, gdy pola danych alertu (`price_eur`, `ci_low`, `ci_high`; `change_pct_day`; `rel_perf_1d_vs_omxh25`)
     są identyczne z `payload` ostatniego wpisu `alerts_log` tego `kind` (nowy mały helper obok `last_fired_at`).
   - cooldown 120 min zostaje bez zmian (ochrona przed oscylacją w sesji).
3. `sentiment_drop` bez zmian (już porównuje z poprzednim odczytem, newsy płyną też w nocy).
4. Docstring modułu: dopisać dwie nowe reguły.

`ai/copilot.py` używa `allow_fire` — bez zmian.

## Testy (`tests/test_alerts.py`)
- autouse fixture: `monkeypatch.setattr(alerts.market, "is_session_open", lambda *a: True)` — istniejące testy niezależne od godziny.
- nowe: forecast break poza sesją nie odpala; ten sam kurs i przedział po upływie cooldownu nie odpala;
  inny kurs po cooldownie odpala; zmiana przedziału (nowa prognoza) odpala; analogicznie po jednym teście dla price_move/divergence.
- `pytest tests/test_alerts.py --basetemp=/dev/shm/...`, potem pełny zestaw plik po pliku jeśli /dev/shm się zapcha.

## Wydanie
`simplify` → `code-review` → skill `release`: bump `config.yaml` 1.2.0 → 1.2.1, wpis w `CHANGELOG.md` (po polsku),
commit, opublikowany release, aktualizacja przez Supervisor.

## Weryfikacja
- testy zielone;
- po aktualizacji: log add-onu bez błędów, `sensor.*_ostatni_udany_import` świeży;
- obserwacja: dziś (sobota) i w nocy brak powiadomień „poza przedziałem”; w poniedziałek w sesji najwyżej jedno,
  kolejne tylko przy innym kursie (sprawdzenie `alerts_log` przez panel/SQL).

## Rollback
Supervisor: przywrócenie 1.2.0 (backup przed aktualizacją) albo `git revert` + wydanie 1.2.2.
