# Nokia Tracker 1.1.1 — poprawki po 1.1.0

## Kontekst
Handoff `2026-12-01-nokia-poprawki-1.1.1.md`: sześć usterek po wydaniu 1.1.0 (PIT-38 jak formularz od 2026).
Repo `/config/addons/nokia_tracker` (PUBLIC, bez realnych kwot), `main` @ dd340fc, na żywo 1.1.0.
Twarde ograniczenia: liczby za lata ≤2025 bez zmian, bez zmian schematu bazy, rollback = release 1.1.0.

Decyzje z wywiadu:
- P1: user kazał sprawdzić wymagania MF. Broszura PIT-38 za 2025 (podatki.gov.pl, s. 6–9): pełne złote
  w poz. 31, 35, 45, 46, 49, 50; poz. 22–30, 33, 34, 47, 48 bez zaokrąglenia (grosze); poz. 33 = poz. 31 × 32;
  poz. 51 do wpłaty. Wyjątek art. 63 §1a dotyczy art. 30a ust. 1 pkt 1–3 (odsetki), nie dywidend (pkt 4).
  Wniosek: urząd nie zna kafelków „Poz. C — podatek” ani „Sekcja G — dopłata” w groszach; od 2026 karta
  pokazuje **tylko pozycje formularza z precyzją formularza**, a „Razem” to poz. 51 = poz. 35 + poz. 49
  (sumuje się dokładnie). Kod (`whole_zloty` dla 31/35/49) już jest zgodny z broszurą; zmienia się tylko widok.
  Lata ≤2025: karta bez zmian.
- P3: jedna lista pozycji w `tax/pit38.py`, jedna etykieta wg formularza; eksport CSV/XLSX dostaje ją
  automatycznie w ASCII.
- P4: poza PIT-38 przychód nazwany „netto (po prowizji)”; rejestr sprzedaży i dokument sprzedaży dostają
  prowizję i przychód brutto. Liczby się nie zmieniają.

Po czym poznamy sukces: na /pit38 2026 kafelki sumują się do poz. 51; telefon 390 px bez poziomego przewijania;
jedna lista pozycji zasila kartę, przewodnik, dossier i eksporty; CSV/strona za 2023–2025 identyczne jak przed
wydaniem; testy par etykieta–kwota przechodzą.

## Etapy (commity na `main`, jedno wydanie 1.1.1 na końcu)

Pliki względem `nokia_tracker/nokia_tracker/`, testy w `nokia_tracker/tests/`. Każdy etap: `tdd`, `addon-conventions`.

### E0 — spis stanu przed (tylko odczyt)
Playwright-ha `/app/5f59858c_nokia_tracker` (iframe `page.frames()[1]`): zapis CSV `pit38/export.csv?year=`
2023–2025 i tekstu karty `/pit38?year=` 2023–2026 oraz `gotowka` do `katalogu poza repo`
(prywatne, poza repo). Kopia planu do `docs/PLAN_poprawki_1_1_1.md` + `docs/ROADMAP_poprawki_1_1_1.md`.

### E1 — jedno źródło pozycji formularza + karta 2026 (P1, P3) — sonnet-worker, „ryzyko” (pieniądze)
- `tax/pit38.py`: `filing_guide` → `filing_positions(...)` zwracające listę
  `{pos, label, value (liczba), unit ("pln"|"pct"), whole (bool), source, key (bool)}`; etykieta wg formularza.
  Format jednym helperem (`whole` → int, inaczej `%.2f`; `pct` → `19%`). `report.filing["positions"]` budowane
  zawsze dla lat ≥2026; `report.guide` = te pozycje tylko gdy rok ma zdarzenia (jak dziś). Kolejność i warunki
  (sprzedaż / dywidendy / strata) bez zmian. `key=True` dla 31, 34, 35, 47, 48, 49, 51 (dzisiejsze kafelki).
- `templates/pit38.html`: gdy `report.filing` → karta „Do wpisania” = kafelki z `positions|selectattr('key')`
  (z precyzją formularza), bez rzędu Poz. C/Sekcja G/RAZEM w groszach; zdanie „Razem = poz. 35 + poz. 49”.
  Gdy brak `filing` (≤2025) → dzisiejszy rząd bez zmian. Tabela przewodnika renderuje te same pozycje.
- `templates/doc_dossier.html`: to samo (pozycje formularza jako tabela zamiast akapitu dla ≥2026; ≤2025 bez zmian).
- `exports/pit38.py::_filing_rows`: wiersze z `positions` (wszystkie), etykieta `ascii_label(f"Poz. {pos} — {label}")`
  (nowy helper w `exports/pit38.py`: `unicodedata` NFKD + `ł→l`), wartość liczbowa jak w formularzu.
- Inne miejsca czytające `filing[...]`/`guide` (`grep -rn "filing\[\|\.guide\|filing_guide"`, m.in. gotówka,
  kreator, integralność) — klucze `filing` zachowane, więc tylko przegląd.
- Testy (red→green): kafelki 2026 sumują się (35 + 49 = 51), brak „Poz. C — podatek” na 2026, jest na 2025;
  `positions` identyczne w karcie, dossier i eksporcie (te same poz. i wartości).
- DONE: pytest zielony; strona 2025 bajtowo ta sama w sekcji karty (test snapshotu tekstu karty 2025).
- NIE RÓB: zmian w `annual_report` liczbach, `whole_zloty`, `db.py`, polityk.

### E2 — telefon (P2) — robię sam (1–2 edycje CSS)
- `static/app.css:231` `.form-actions` → `flex-wrap: wrap`. Przed edycją sonda Playwright 390 px:
  `/pit38?year=2025`, `?year=2026`, otwarte menu `.nav-group-links`; jeśli menu też wychodzi poza ekran,
  poprawka w regułach `.nav.js-nav .nav-group-links` (≈`app.css:85`). Skill `impeccable` do oceny.
- Weryfikacja na żywo po wydaniu (scrollWidth ≤ innerWidth na /pit38, /sprzedaze, /settings).

### E3 — brutto/netto poza PIT-38 (P4) — haiku-worker
- `views/sales.py`: per sprzedaż `fee_pln = fee_eur × kurs NBP sprzedaży`, `gross_pln = revenue_pln + fee_pln`;
  sumy `totals.fee_pln`, `totals.gross_pln`.
- `templates/sales.html`: kafelek „Przychód netto”, nowe kafelki/kolumny „Prowizja PLN”, „Przychód brutto PLN”;
  `templates/doc_sale.html`: prowizja PLN i przychód brutto; etykiety „Przychód netto (po prowizji)” w
  `_alloc_detail.html`, `lots.html`, `withdrawal.html`, `doc_simulation.html`.
- Testy: brutto − prowizja = netto; sprzedaż z `reported_*` pokazuje brutto bez podwójnej prowizji
  (spójnie z `_add_sale_fees`, które pomija takie sprzedaże).
- NIE RÓB: zmian liczb netto ani silnika.

### E4 — domyślna polityka w jednym miejscu (P5) — haiku-worker
- `settings.py`: `DEFAULT_COST_BASIS_POLICY = "own_plus_drip"`, użyte w `DEFAULTS`; `main.py:103`,
  `web/routes_ustawienia.py:57` i wszystkie `cfg.get("cost_basis_policy", "own_only")` (20 miejsc z
  `grep -rn own_only`: sensors, portfolio, breakdown, advisor (też domyślny parametr :177), views/{sales,documents},
  ai/{prompts,copilot,chat}, tax/{trace,policy,losses,pit38,whatif}) oraz `sensors.py:331,372`
  (`policies["own_only"]` jako zapas) → stała.
- NIE RÓB: `tax/policy.py:18,24` (definicje polityk), `db.py` CHECK, komentarze/docstringi opisujące polityki.
- Test: grep-test, że poza `tax/policy.py`/`db.py` nie ma literału `"own_only"` jako zapasu; istniejące testy zielone.

### E5 — testy eksportów i lat przed 2026 (P6) — haiku-worker
- `tests/test_exports_*`: CSV i XLSX za 2026 — każda para (etykieta poz. X, kwota) zgadza się z `report.filing.positions`;
  za 2025 — brak pozycji formularza, są wiersze PIT/ZG (kraj, dochód, podatek) i Sekcja G z wartościami z raportu.
- `tests/test_tax_pit38.py`: rok 2025 z dywidendą — `pit_zg` (dochód = brutto, podatek = pobrany), `filing is None`,
  `total_due_pln` w groszach jak dotąd.

E3, E4, E5 mają rozłączne pliki → paczki W1..W3 równolegle po E1 (E5 zależy od `positions` z E1).
Po każdej paczce: claimcheck + `verifier` z BASELINE.

### Wydanie (po E5, bez pytania)
`simplify` → `code-review` (+ silent-failure-hunter, pr-test-analyzer, security general-purpose na
`git -C /config/addons/nokia_tracker diff dd340fc..HEAD`) → pełny pytest w tle (komenda z handoffu, ~20 min) →
`release` 1.1.1 (bump `nokia_tracker/config.yaml`, CHANGELOG, release published) → `ha_manage_app check_updates`
→ `ha_manage_updates install` `update.nokia_tracker_update` `backup=true` (jeden raz, timeout to norma) →
weryfikacja na żywo: CSV i karta 2023–2025 = spis z E0 (diff), 2026: kafelki sumują się do poz. 51, ta sama
kwota w PIT-38 i Gotówce, 390 px bez poziomego przewijania, konsola bez błędów → zamknięcie ROADMAP.

## Rollback
Każdy etap to commit (`git revert`). Po wydaniu: reinstalacja 1.1.0 z backupu add-onu zrobionego przy aktualizacji
albo release 1.1.2 z revertem. Brak migracji danych.
