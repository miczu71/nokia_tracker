# ROADMAP — audyt podatkowy (1.1.0)

Raport z audytu (z danymi) jest poza repo. Tu tylko kroki w kodzie.

## Etapy
- [x] E0 — raport poza repo. Wynik: wyciąg Computershare nie zawiera daty wypłaty (ma record date i dzień
  reinwestycji, obie różne od dat spółki); w 2026 sprzedaże w bazie zgodne z wyciągiem.
- [ ] E1 — data wypłaty dywidendy: kolumna `dividends.payment_date` (migracja + test `user_version`),
  źródło daty do ustalenia z userem przed E1 (importer jej nie ma); rok i kurs NBP z `COALESCE(payment_date, pay_date)`; `data_fixes` przelicza tylko
  wiersze od 2026 (kopia bazy `*.pre-audyt` przed przeliczeniem).
- [ ] E2 — PIT-38 jak formularz: PIT/ZG = dochód ze sprzedaży (art. 30b), przychód brutto i prowizja
  w kosztach, wartości „do wpisania” w pełnych złotych, te same w CSV/XLSX.
- [ ] E3 — domyślna polityka kosztu `own_plus_drip`; przełączenie na produkcji w UI po zgodzie usera.
- [ ] Wydanie: simplify → code-review → release 1.1.0 → weryfikacja na żywo.

## Ograniczenia
- Lata do 2025 włącznie bez zmian liczb (już rozliczone, ręczne `reported_*` zostają).

## Rollback
Release 1.0.0; migracja tylko dodaje kolumnę.

## Weryfikacja
`pytest`; na żywo `/pit38?year=2026` zgodne z raportem E0, rok 2025 identyczny jak przed zmianą.
