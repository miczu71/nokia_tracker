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
- [x] E3 — domyślna polityka kosztu `own_plus_drip` (tylko świeże instalacje; baza trzyma starą wartość).
  Pełny pytest: 1464 passed, 7 skipped, 2 failed (te same co przed zmianą). Przełączenie na produkcji w UI
  po zgodzie usera, przy weryfikacji wydania: najpierw porównać rok 2025 dla obu polityk.
- [x] E4 — karta „Jak wypełnić PIT-38” na stronie PIT-38 (od 2026), także w druku; poz. 49 z 47 − 48. Testy
  PIT-38, dossier i eksportów: 73 passed, 2 skipped; podgląd mobilny bez błędów konsoli. Pełny pytest przy wydaniu.
  Po publikacji wzoru za 2026 (początek 2027) zweryfikować pozycje ponownie (`docs/PLAN_audyt_podatki_E4.md`).
- [x] simplify i code-review (+ ciche błędy, testy, bezpieczeństwo: czysto), poprawki w kodzie. Testy PIT-38:
  59 passed. Pełny pytest po poprawkach JESZCZE NIE uruchomiony.
- [x] Wydanie 1.1.0 (2026-12-01). Pełny pytest: 1475 passed, 7 skipped, 2 failed: test PDF przechodzi
  z `requirements-pdf.txt`, test wykresu miał sztywne daty (poprawiony; powiązane pliki: 91 passed). Na żywo:
  strona i CSV za 2023–2025 identyczne jak przed aktualizacją, 2026 zgodne z E0, „Gotówka” = poz. 51, konsola
  bez błędów. Produkcja przełączona na `own_plus_drip` w Ustawieniach (zgoda usera, 2026-12-01).

Zauważone przy weryfikacji, niepoprawione: na stronie PIT-38 kafelki w groszach nie sumują się do „Razem do
zapłaty” (poz. 51, pełne złote); rząd przycisków eksportu wystaje na telefonie (było przed 1.1.0).

Świadomie niezrobione (do raportu wydania): pozycje formularza wypisane w 4 miejscach (karta, kafelki, dossier,
eksporty); przychód brutto tylko w PIT-38, inne widoki netto; fallbacki `own_only` w `.get()` poza formularzem
ustawień; brak testów par etykieta–kwota w eksportach i PIT/ZG przed 2026.

## Ograniczenia
- Lata do 2025 włącznie bez zmian liczb (już rozliczone, ręczne `reported_*` zostają).

## Rollback
Release 1.0.0; bez zmian schematu bazy.

## Weryfikacja
`pytest`; na żywo `/pit38?year=2026` zgodne z raportem E0, rok 2025 identyczny jak przed zmianą.
