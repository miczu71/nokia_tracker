# ROADMAP — audyt podatkowy (1.1.0)

Raport z audytu (z danymi) jest poza repo. Tu tylko kroki w kodzie.

## Etapy
- [x] E0 — raport poza repo. Wynik: wyciąg Computershare nie zawiera daty wypłaty (ma record date i dzień
  reinwestycji, obie różne od dat spółki); w 2026 sprzedaże w bazie zgodne z wyciągiem.
- [x] E1 — POMINIĘTY (decyzja usera, 2026-12-01). Daty wypłaty nie ma ani w wyciągu PDF, ani w eksporcie
  transakcji (tam jest dzień roboczy po record date). Rok i kurs NBP dywidendy zostają od record date; wpływ
  pomijalny. E2 opisuje to ograniczenie w README.
- [x] E2 — PIT-38 jak formularz (od 2026): przychód brutto i prowizja w kosztach, pełne złote z numerami
  pozycji (34 = 0, 47/48/49), ostrzeżenie przed fińskim podatkiem w poz. 34, PIT/ZG „niewymagany”
  (decyzja usera po sprawdzeniu umowy i broszury); to samo w CSV/XLSX/dossier. Commit 460d0b1; testy PIT-38,
  dossier i eksportów 75 passed, 5 skipped. Dwa testy poza zakresem padają też bez tej zmiany.
- [ ] E3 — domyślna polityka kosztu `own_plus_drip`; przełączenie na produkcji w UI po zgodzie usera.
- [ ] Wydanie: simplify → code-review → release 1.1.0 → weryfikacja na żywo.

## Ograniczenia
- Lata do 2025 włącznie bez zmian liczb (już rozliczone, ręczne `reported_*` zostają).

## Rollback
Release 1.0.0; bez zmian schematu bazy.

## Weryfikacja
`pytest`; na żywo `/pit38?year=2026` zgodne z raportem E0, rok 2025 identyczny jak przed zmianą.
