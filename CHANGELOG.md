# Changelog

## [1.2.2] - 2026-12-19

- Ustawienia przyjmują nazwany łańcuch routera (`auto:<profil>`) jako model AI. Lista nie oznacza go już jako „bez
  wsparcia JSON schema”, bo router pomija dostawców bez `response_format` i przechodzi na kolejny model. Dzięki temu
  jeden model z małym dziennym limitem (np. 20 zapytań) nie blokuje już ocen newsów błędem HTTP 429. Opcja
  `local_llm_model` w konfiguracji add-onu działa tylko przy pierwszym starcie, dalej model zmienia się na Ustawieniach.

## [1.2.1] - 2026-12-19

- Alerty zależne od kursu („Kurs wyszedł poza przedział prognozy”, ruch dzienny w %, odstawanie od OMXH25) przychodzą
  tylko w trakcie sesji (10:00–18:30 czasu Helsinek, dni robocze) i tylko gdy dane różnią się od ostatniego
  powiadomienia tego rodzaju. Wcześniej ten sam alert wracał co 2 h, także w nocy i w weekend, bo po zamknięciu giełdy
  kurs stoi w miejscu. Alert o spadku sentymentu bez zmian.

## [1.2.0] - 2026-12-12

- Nowa encja `sensor.nokia_tracker_last_ok` („Ostatni udany import”): czas ostatniego przebiegu kursów i notowań,
  który doszedł do publikacji. Po błędzie czas zostaje, a atrybuty `last_attempt` i `last_error` (sam typ błędu)
  pokazują ostatnią próbę. Dla monitora nocnych importów w HA.

## [1.1.3] - 2026-12-11

- Żywa cena z Avanzy znów działa. Avanza wyłączyła stary adres API (`market-guide`, błąd HTTP 404 w logu co 10 minut);
  dodatek czyta teraz cenę z `stock-guide/{id}/quote`. Gdy Avanza nie odpowiada, cena nadal przychodzi z Yahoo.

## [1.1.2] - 2026-12-05

- Ikona w pasku bocznym HA: `fav:nokia` zamiast `mdi:chart-timeline-variant-shimmer`. Wymaga własnego zestawu ikon `fav:` w Home Assistant; bez niego pozycja menu nie ma ikony.

## [1.1.1] - 2026-12-01

Liczby się nie zmieniają.

### Zmieniono
- Od 2026 karta „Do wpisania w deklarację” i dokumentacja roczna pokazują tylko pozycje z formularza PIT-38,
  z jego precyzją. Eksport CSV/XLSX ma nagłówek „Do wpisania w deklaracji” i zawiera wszystkie pozycje.
- Poza PIT-38 przychód po prowizji jest nazwany „netto (po prowizji)”.
- Zapasowa polityka kosztu (gdy brak klucza w ustawieniach) to `own_plus_drip`.

### Dodano
- Rejestr i dokument sprzedaży pokazują prowizję w PLN i przychód brutto. Przy sprzedaży z ręcznie wpisanymi
  wartościami prowizja nie jest doliczana (jak w PIT-38).

### Poprawiono
- Telefon: przyciski eksportu PIT-38 się zawijają, menu „Dane” mieści się na ekranie.

## [1.1.0] - 2026-12-01

Lata do 2025 włącznie liczą się i wyświetlają jak dotąd.

### Dodano
- **PIT-38 jak formularz (od 2026):** przychód brutto i prowizja w kosztach, kwoty do wpisania w pełnych złotych
  z numerami pozycji, ostrzeżenie przed wpisaniem fińskiego podatku od dywidend w poz. 34, PIT/ZG oznaczony jako
  niewymagany. To samo w CSV, XLSX i dokumentacji.
- **Karta „Jak wypełnić PIT-38”** (od 2026), także w widoku do druku.
- Ostrzeżenia, gdy kwot nie należy przepisywać bez sprawdzenia: dywidenda bez kursu NBP, odliczona strata większa
  niż dochód, sprzedaż z ręcznie wpisanym tylko przychodem albo tylko kosztem, rok po 2026.

### Zmieniono
- Od 2026 kwotą do zapłaty (także na stronie „Gotówka” i przy zamknięciu roku) jest poz. 51 w pełnych złotych.
- Domyślna polityka kosztu to `own_plus_drip`. Dotyczy tylko świeżych instalacji; istniejąca baza zachowuje
  zapisaną politykę (zmiana w Ustawieniach przelicza też widoki starszych lat).

## [1.0.0] - 2026-11-09

### Zmieniono

- **Wersja 1.0.0** — uznana za stabilną; bez zmian w działaniu.

## [0.30.1] - 2026-10-19

### Zmieniono

- Zapytania do routera LLM niosą nagłówek `User-Agent: ha-nokia/<wersja>`, dzięki czemu panel LLM (:3004) pokazuje, który add-on używa którego modelu. Bez zmian w działaniu.

## [0.30.0] - 2026-10-07

### Usunięto
- **Gemini i Anthropic jako dostawcy AI.** Dodatek woła już tylko lokalny router `freellmapi`,
  który sam przełącza się między dostawcami. Usunięte moduły `ai/gemini.py` i
  `ai/anthropic_api.py`, zależność `anthropic` oraz opcje konfiguracji `ai_fallback`,
  `gemini_api_key`, `gemini_model`, `anthropic_api_key`, `anthropic_model` i
  `ai_max_calls_per_day` (pula tylko dla płatnych dostawców). Supervisor odrzuca je przy
  aktualizacji, więc zapisane klucze znikają z konfiguracji dodatku.
- Na Ustawieniach: pola „Fallback”, „Model Gemini” i „Model Anthropic”.

### Zmieniono
- `ai_primary` przyjmuje `local` albo `off`. Stara wartość `gemini`/`anthropic` w bazie
  dodatku jest traktowana jak `local`.
- `sensor.nokia_tracker_ai_provider_active` pokazuje `local` albo `off`.

## [0.29.2] - 2026-10-07

### Naprawiono
- **Dzienny digest pokazywał „Wynik” rzędu +8000%.** Linia liczyła koszt według aktywnej
  polityki podatkowej (`own_only`), w której akcje LTI, dokładka i DRIP mają koszt 0. Gdy
  z otwartych lotów zostaje niewiele własnych zakupów, koszt bazowy spada do kilkuset EUR
  i wynik traci sens, a nawet znak (wynik od wartości przy nabyciu był ujemny). Digest
  pokazuje teraz dwie linie:
  - `Dziś: ±X EUR / ±Y PLN`: dzisiejsza zmiana wartości posiadanych akcji
    (zmiana kursu × liczba akcji),
  - `Wynik od nabycia: ±X EUR (±Z%)`: wartość rynkowa minus wartość wszystkich otwartych
    lotów w dniu nabycia (polityka `all_at_acquisition`).
  Polityka podatkowa, sensory (`unrealized_pnl_*`, `total_return_pct`), pulpit i PIT-38
  bez zmian.

## [0.29.1] - 2026-08-29

Znalezione przy zgłoszeniu „401 unauthorized przy otwieraniu dokumentu/PDF sprzedaży w
aplikacji Companion na telefonie" — na komputerze te same linki działały.

### Naprawiono
- **10 linków wewnętrznych z `target="_blank"` gubiło sesję ingressu w aplikacji
  Companion (401: Unauthorized).** WebView Companion nie implementuje
  `onCreateWindow`/`setSupportMultipleWindows` — nawigacja do nowego okna trafia poza
  ramkę, która niesie ciasteczko `ingress_session`; Supervisor odrzuca żądanie zanim
  dotrze do dodatku. Dotyczyło NIE TYLKO dokumentów dowodowych (E10: „Dokument"/„PDF"
  na `/sales`, „Dokumentacja (HTML)"/„(PDF)" na `/pit38`, „Dokument (HTML)"/„(PDF)" na
  `/wyplata`) — ten sam problem miało „Widok do druku" na `/pit38`, `/plan`, `/wyniki`
  i `/wyplata`, sprzed wielu wersji. Sam dodatek nigdy nie zwracał 401 (brak jakiejkolwiek
  warstwy auth w kodzie) — potwierdzone, że zwykłe pobrania w tej samej ramce (Eksport
  CSV/XLSX na `/pit38`) zawsze działały poprawnie na tym telefonie. Fix: usunięty
  `target="_blank"` z tych 10 linków — otwierają się teraz w tej samej ramce, powrót
  przyciskiem wstecz (działa identycznie w Companion i w przeglądarce). Linki zewnętrzne
  (nbp.pl, źródła newsów, BofA Private Bank) zostają w nowej karcie bez zmian. Nowy
  strażnik (`tests/test_web_routing.py::test_internal_links_do_not_open_new_window`)
  łapie statycznie każdy przyszły `<a href="{{ url_for(...) }}" target="_blank">`.

## [0.29.0] - 2026-08-28

Dokumenty dowodowe HTML/PDF dla symulacji i zrealizowanych sprzedaży — patrz
`docs/PLAN_E10_dokumenty.md`. Cel: móc wynieść z aplikacji to, co dziś widać tylko na
ekranie — pełny ślad FIFO do numeru tabeli NBP łącznie z prowenniencją (skąd dana liczba
w bazie pochodzi) — jako samodzielny plik, na dowód do urzędu skarbowego albo do
własnego archiwum.

### Dodano
- **`breakdown.sale_traces()` — ślad „skąd ta liczba" dla zrealizowanych sprzedaży
  (8 kwot, symetrycznie do `withdrawal_traces()` na `/wyplata`).** W odróżnieniu od
  `/wyplata` (dane z formularza) sprzedaż jest w pełni odtwarzalna z bazy — awarie
  domykania są ZBIERANE, nie tylko pomijane, i `integrity.py::_breakdown_not_closed`
  powtarza je co noc dla bieżącego roku podatkowego, tak jak dziś robi to dla `/`.
  Nadpisanie „Zgłoszonej wartości" (krok 20) przechodzi z cichego `close_sum` (który by
  zawsze wybuchał) na `close_formula` z jawnym składnikiem „korekta do wartości
  zgłoszonej" — realny ślad FIFO per lot zostaje widoczny mimo nadpisania. `/sales`
  dostaje przy okazji te same rozwijane ślady co `/` i `/wyplata` (`sales_view(...,
  with_traces=True)`).
- **Trzy dokumenty dowodowe, HTML i PDF, na trzech nowych trasach**:
  `GET /sales/<id>/dokument.{html,pdf}` (jedna zrealizowana sprzedaż), `GET
  /wyplata/dokument.{html,pdf}` (symulacja — te same parametry co `/wyplata`, z blokiem
  „Parametry symulacji" i query stringiem do odtworzenia wyniku), `GET
  /pit38/dokumentacja.{html,pdf}` (pełne dossier roczne: Poz. C w trzech politykach,
  Sekcja G, PIT/ZG, strata z lat ubiegłych, załącznik — rejestr sprzedaży ze śladem per
  lot). Każdy dokument niesie nagłówek (wersja aplikacji, schemat bazy, aktywna polityka
  kosztu z podstawą prawną, suma kontrolna SHA-256 licząca się z danych, nie z
  wyrenderowanego pliku — ten sam skrót dla HTML i PDF tej samej pozycji) i jest w pełni
  samodzielny: bez nawigacji aplikacji, bez `url_for`, CSS wklejony inline — otwiera się
  identycznie za rok, na innym komputerze, bez dostępu do dodatku.
- **PDF przez WeasyPrint** (`exports/pdf.py`), instalowany jako osobny
  `requirements-pdf.txt` z `--only-binary=:all:` — brak gotowego koła (np. architektura
  bez wsparcia) degraduje build do HTML-only zamiast wielominutowej kompilacji pod QEMU;
  brak biblioteki w runtime degraduje trasę `.pdf` do 503 z odnośnikiem do `.html`,
  zamiast wywalać cały dodatek. Jeden render naraz (`Semaphore`) — WeasyPrint trzyma
  całe drzewo layoutu w pamięci.
- **Zbiorcza notka zamiast powtórzeń, gdy plik wyciągu źródłowego nieznany.** Loty z
  importu sprzed retencji snapshotów (0.23.0) dostają w śladzie kompaktowy znacznik
  zamiast pełnego zdania powtórzonego w każdym wierszu tabeli — jedna notka z liczbą
  dotkniętych pozycji pod tabelą.
- **Strażnik rozmiaru dla rocznego dossier.** Powyżej 200 alokacji sprzedaży-lotu w
  jednym roku dokument pokazuje tylko tabelę zbiorczą (sumy per sprzedaż), nie pełny
  ślad FIFO każdej z nich — z jawną notką i odnośnikiem do dokumentu pojedynczej
  sprzedaży, gdzie pełny ślad zostaje zawsze dostępny.

### Naprawiono
- **`/wyplata?print=1` gubił parametry symulacji.** Link do widoku druku budował się z
  samego `direction`+`print=1` — cena/opłata/data/cel/ilość znikały, więc „Widok do
  druku" pokazywał pusty formularz zamiast policzonego wyniku. Parsowanie parametrów
  wydzielone do `_wyplata_params()`, współdzielone teraz przez stronę, oba dokumenty i
  link do druku.

## [0.28.0] - 2026-08-28

Cztery zgłoszenia użytkownika w jednym wydaniu — patrz `docs/PLAN_0_28_0_ui_porzadki.md`.
Cel wspólny dla wszystkich czterech: aplikacja czyta dane wyłącznie z wyciągów
Computershare, wszystko poza tym jest symulacją bez zapisu — bez formularzy, które mogą
po cichu rozjechać saldo z wyciągiem (trzy takie incydenty w historii: 0.24.2, E9/0.25.0,
0.27.0).

### Zmieniono
- **„Stan konta" — ślad „Dywidendy netto" od najnowszej wypłaty.** Po rozwinięciu kafelka
  lista szła dotąd od najstarszej dywidendy; `breakdown.py::_portfel_dividends_net()`
  sortuje teraz `ORDER BY pay_date DESC, id DESC`. Kolejność wierszy nie wpływa na
  wyświetlaną sumę (liczoną niezależnie z `dividends_net_eur`).
- **`/loty` i `/pit38` tłumaczą, dlaczego trzy polityki kosztu bywają identyczne.** Gdy
  sprzedaż ma ręcznie wpisaną „Zgłoszoną wartość" (krok 20, `/sales`), silnik wnosi tę
  samą kwotę kosztu do wszystkich trzech polityk — arkusz użytkownika nie ma trzech
  wariantów. Nowa `tax/policy.py::reported_override_summary()` + wspólne makro
  `policy_override_note()` (`_macros.html`) pokazują to jednym zdaniem z linkiem do
  Sprzedaży, zamiast zostawiać trzy identyczne liczby bez wyjaśnienia. Dane pozostają
  nietknięte — deklaracja jest już złożona.
- **`/pit38` bez karty „Co jeśli sprzedam teraz".** Dublowała `/wyplata` gorszą
  matematyką (uproszczony podatek pojedynczej sprzedaży zamiast modelu rocznego ze
  stratą z lat ubiegłych). Zastąpiona jedną linią z linkiem do Wypłaty.

### Usunięto
- **Formularze ręcznego wpisu danych: „Dodaj lot", „Zarejestruj sprzedaż" (`/loty`),
  ręczny „Stan posiadania" (`/portfolio`), „Dodaj wypłatę dywidendy" (`/dywidendy`)** —
  wraz z ich trasami zapisu (`POST /lots`, `POST /lots/sell`, `POST /portfolio`,
  `POST /dividends`) i podglądami JSON (`/api/preview/lot`, `/sale`, `/dividend`). Jedynym
  źródłem prawdy dla lotów, sprzedaży i dywidend są teraz wyciągi Computershare
  (`/imports`) — sprzedaż wykrytą w PDF księguje jednym klikiem przycisk „Zatwierdź jako
  sprzedaż". `/sales` (cofnięcie sprzedaży, „Zgłoszona wartość") i harmonogram dywidend
  WZA (`/dywidendy`) zostają — to narzędzia korekty i prognozy, nie wprowadzania nowych
  danych z zewnątrz. Silnik (`tax/lots.py`, `tax/dividends.py`) bez zmian, nadal używany
  przez importer.

## [0.27.2] - 2026-08-28

Znalezione przy odpowiadaniu na pytanie „dlaczego podatek od dywidend na Gotówce jest
dodatni, skoro część została już zapłacona w Finlandii i można ją odzyskać".

### Dodano
- **`/gotowka` pokazuje odzysk z Vero i skład podatku.** Karta „Podatek PIT-38"
  dostaje kafelek „Do odzyskania z Vero" (nadwyżka podatku pobranego w Finlandii
  ponad stawkę traktatową — Polska zalicza na poczet Belki tylko 15%, więc np. przy
  35% pobranym u źródła 20 pp nigdy nie trafia do polskiego zobowiązania i wraca
  wnioskiem do fińskiego Vero, nie przez PIT-38) oraz podpis pod kafelkiem „Należny"
  rozbijający kwotę na sprzedaż vs dywidendy. `cash.py::tax_liability()` dokłada trzy
  pola (`due_from_sales_pln`, `due_from_dividends_pln`, `reclaimable_from_finland_pln`)
  czytane z już policzonego `tax/pit38.py::annual_report` — zero nowej matematyki.
  Twarda zasada: kwota do odzyskania z Vero NIGDY nie pomniejsza „Do zapłaty" — to
  inny urząd, inne zobowiązanie.

## [0.27.1] - 2026-08-28

Znalezione przy odpowiadaniu na pytanie „skąd wartość podatku na ekranie Gotówka za
2026, skoro nie było sprzedaży" (odpowiedź: to podatek od 3 dywidend — sekcja G
PIT-38, DRIP nie zwalnia z podatku mimo że gotówka nigdy nie ląduje na koncie).

### Naprawiono
- **`cash.py::ledger()` — kafelek „Łącznie (wszystkie lata)" na `/gotowka` pokazywał
  sumę tylko WYBRANEGO roku, nie wszystkich lat.** `ledger()` wołał
  `sale_proceeds(conn, year=year)` z filtrem roku, więc `total_pln`/`total_eur` (pole
  podpisane w szablonie jako „wszystkie lata") wychodziło identyczne z kafelkiem
  „W {rok}" obok. Fix: `ledger()` woła `sale_proceeds(conn)` bez filtra — `by_year`
  dostarcza rok wybrany, `total_pln`/`total_eur` prawdziwą sumę narastającą. Efekt
  uboczny (zamierzony): karta „Wpływy ze sprzedaży" przestaje pokazywać stan pusty
  dla roku bez sprzedaży, jeśli sprzedaże były w latach wcześniejszych.

## [0.27.0] - 2026-08-28

Fix znaleziony po imporcie wyciągu 2026-08-27 (uwolnienie 4 transz dopasowania ESPP za
poprzedni okres) — trzeci raz z rzędu ten sam mechanizm produkuje rozjazd (0.24.2 —
2025-08-28, E9/0.25.0, ten), tym razem naprawiony **w kodzie**, nie tylko w danych.
`/imports` pokazywał: Akcje 3 030,4097 (wyciąg) vs 3 123,6880 (baza), +93,2782 szt.;
„Transze oczekujące (RSU)" i „Suma" na „brak danych".

### Naprawiono
- **`importers/computershare_pdf.py::import_statement` — podwójne księgowanie
  uwolnienia dopasowań ESPP.** „Vested Matching Shares" (snapshot stanu posiadania,
  per-transza, zaokrąglone do 2 m.d.) i Withhold-to-Cover Typ A (transakcja, ZBIORCZA
  dla całej kohorty odblokowanej tego samego dnia) opisują TO SAMO zdarzenie, gdy daty
  się pokrywają — kod już to wiedział (używał tego do etykietowania `lot_type`), ale
  księgował oba jako osobne loty. Teraz pętla "Vested Matching Shares" pomija wiersz,
  gdy jego data ma odpowiadający lot puli (z tego importu albo już wcześniej
  zaimportowany), ze strażnikiem: gdy Σ wierszy snapshotu przekracza pulę o więcej niż
  zaokrąglenie druku, to nie duplikat — konflikt do kolejki, nie ciche pominięcie.
- **`_LEADING_NUM_RE` (kontrola krzyżowa „Assets by type")** — wymagał kropki
  dziesiętnej, więc sumy całkowite bez części dziesiętnej (np. „1 266" gdy jedyne
  pozostałe transze RSU sumują się do 633+633) dawały `None` zamiast liczby — ta sama
  klasa błędu co naprawiona w 0.17.1 dla „Entitled Quantity", w nowym miejscu.
- **`tax/grants.py::link_pooled_release()` (nowa, uogólnienie E9)** — transze ESPP
  odblokowane tego samego dnia co lot puli dostają `pooled_lot_id` automatycznie, przy
  KAŻDYM imporcie, zamiast czekać na ręczną jednorazową naprawę per data (jak
  `link_pooled_espp_match_2025_08` w 0.25.0). Strażnik: Σ transz musi mieścić się w
  ilości puli + tolerancja, inaczej nic nie podpina.
- **Dane produkcyjne** (`data_fixes.py`, wołane przy starcie): usunięte 4 fantomowe
  loty `matched` z 2026-08-27 (19,29+29,24+17,37+28,99 szt., podwójnie liczone
  względem lotu puli 94,89909 szt.) i drugi, mniejszy egzemplarz tego samego bugu z
  2025-08-28 (lot 0,48 szt., pozostałość ilościowa duplikatu wobec puli 101,396662
  szt. — odkryty przy okazji uogólniania naprawy w kodzie). Drugi wymaga przeliczenia
  FIFO sprzedaży #1 (2025-10-27) — suma alokacji zostaje 784,0 szt., zmienia się tylko
  rozkład na loty; `reported_cost_pln`/`reported_revenue_pln` (nadpisania PIT-38)
  nietknięte.
- **`integrity.py` — nowy niezmiennik `duplicate_match_release`** (`error`): lot
  `vested_matching` i lot puli `vested_release` na tę samą datę uwolnienia. Gdyby ta
  para kiedykolwiek znowu powstała, złapie to od razu, zamiast czekać na kolejny
  rozjazd salda przy następnym imporcie.

### Zbadano (bez zmiany kodu)
- Rozjazd -1,6118 szt. (znany od E9/0.25.0, przyczyna nadal nieznana) tą naprawą
  **nie** znika — po usunięciu lotu 0,48 szt. wynosi -2,0918 szt. To poprawka w dobrą
  stronę: usuwamy nieistniejące akcje, więc odsłaniamy realny brak zamiast go maskować.
  Tolerancja **nie** została podniesiona.

### Zweryfikowano
1414 testów (1374 → 1414, ~40 nowych: parser liczb całkowitych, dedup importera,
`link_pooled_release`, obie naprawy danych, nowy niezmiennik), zero regresji. Przy
okazji naprawiony niezależny, przedawniony test (`test_sensors.py` — asertował na
sztywno wpisanej dacie 2026-08-27, kalendarz go dogonił). Weryfikacja Playwright na
produkcji po wdrożeniu, z re-importem wyciągu 2026-08-27/28.

## [0.26.0] - 2026-08-24

Konsensus cen docelowych analityków obok prognozy AI (`docs/PLAN_0_26_0_konsensus.md`) —
dotąd `/rynek` pokazywał wyłącznie prognozy własnego modelu, bez żadnego niezależnego
punktu odniesienia. Pozycja przeniesiona z backlogu (`docs/ROADMAP.md`), z jedną zmianą
źródła: nie Finnhub (`/stock/price-target` płatny, darmowy tier nie obejmuje Helsinek),
tylko Yahoo Finance `quoteSummary` + fallback stockanalysis.com. Liczby zweryfikowane na
żywo 2026-08-24 (4,65 / 10,32 / 10,13 / 18,00 EUR, 22-23 analityków, rating „Hold") —
oba źródła zgodne co do centa.

### Dodano
- **`providers/yahoo_analyst.py`** — Yahoo `quoteSummary` v10 (w odróżnieniu od `/chart`
  v8 używanego dla cen, wymaga pary cookie+crumb). Każde wywołanie robi pełny handshake
  (`fc.yahoo.com` → 404 oczekiwany, ustawia cookies → `getcrumb` → `quoteSummary`); crumb
  odrzucony w trakcie (401) dostaje jeden ponowny pełny handshake, nie zwykły retry.
- **`providers/stockanalysis.py`** — fallback HTML (BeautifulSoup, zero nowej zależności),
  aktywny tylko za zgodą `allow_scrape_fallback` (ustawienie istniało od dawna,
  zarezerwowane, bez konsumenta — ten moduł jest jego pierwszym). Zasada „parser milknie,
  nie rzuca": zmiana struktury strony → `None` + log warning, nigdy wyjątek.
- **`analyst.py`** — orkiestracja: Yahoo → stockanalysis (jeśli dozwolone) → dzienny
  snapshot `analyst_targets` (migracja v14) → warunkowy wiersz-lustro w `forecasts`
  (`source='consensus'`), zapisywany TYLKO przy zmianie targetu. `forecasts.source`
  (domyślnie `'ai'`) rozróżnia prognozę AI od konsensusu w TEJ SAMEJ tabeli — zero drugiej
  implementacji MAPE, `settle_due()`/`accuracy_pct()` rozliczają oba tą samą ścieżką.
- Karta **„Konsensus analityków”** na `/rynek` (niska/średnia/wysoka, liczba analityków,
  rating, dystans do dzisiejszej ceny, źródło i wiek danych) i karta **„Portfel w
  scenariuszach analityków”** na `/` (wartość dzisiejszej pozycji przy cenie
  niskiej/średniej/wysokiej — zero nowej matematyki, `portfolio.position_values_auto()`
  wywołane trzykrotnie z ceną konsensusu; jawnie oznaczone jako scenariusz cenowy, nie
  prognoza). Kolumna „Źródło” (AI / Analityk) na `/forecasts`.
- Konsensus jako wsad dla promptu AI (`ai/prompts.py::daily_analysis_prompt`) — model
  proszony o jawne odniesienie się do niego w uzasadnieniu rekomendacji.
- Sensor MQTT `analyst_target_mean_eur` (atrybuty: `low`/`high`/`n_analysts`/`rating`/
  `source`/`as_of_date`).
- Nowy dzienny job `refresh_analyst_consensus_job` (30 min przed `analysis_time`, żeby
  prompt AI zawsze widział świeży konsensus tego samego dnia) — czysty odczyt w
  `publish_sensors()`/`views/`, zapis (sieć) tylko w tym jednym miejscu.

### Uwagi
- 1384 testy zielone (+44), `test_tax_*.py` bez zmian — `tax/` nietknięte.
- Świadome odstępstwo: `analyst_targets` NIE trafiło do `backup.py::_CSV_TABLES` — ta
  lista jest zarezerwowana dla danych niemożliwych do odtworzenia z zewnętrznego źródła
  (loty/sprzedaże/dywidendy); konsensus jest odtwarzalny przy najbliższym pollu, jak
  `quotes`/`forecasts`, które też są wyłączone.

## [0.25.0] - 2026-08-24

Fix błędu „dane wewnętrznie sprzeczne" zgłoszonego przez użytkownika — nocny kontroler
spójności (`main.py`, 6:35) wysyłał codzienny push o `stale_pending_vest` dla transzy
ESPP 24,42 szt. (grant 2024-10-21, vest 2025-08-01), którą 0.24.2 świadomie cofnęło do
`pending`/`lot_id=NULL` (jej akcje są już policzone w zbiorczym locie Withhold-to-Cover
`vested_release:2025-08-28:3.71:101.396662`, patrz 0.24.2). Kontroler nie umiał odróżnić
tego POPRAWNEGO stanu od realnej luki. Ten sam brak modelu psuł też: `/imports` (pozycje
„Transze oczekujące (RSU)" i „Suma" spadały na „brak danych" — 24,42 szt. > tolerancja),
`/grants` (badge „zaległe — sprawdź wyciąg" mimo że transza jest wydana) i sensor MQTT
`unvested_qty` (zawyżony o 24,42 szt.).

### Naprawiono
- **`vests.pooled_lot_id` (nowa kolumna, migracja v13)** — transza wydana w ZBIORCZYM
  locie ma teraz `status='vested'`, `lot_id=NULL`, `pooled_lot_id` wskazujący na lot
  dzielony z innymi transzami, zamiast wracać do `pending` bez żadnego śladu uwolnienia.
  Nowa naprawa danych `data_fixes.py::link_pooled_espp_match_2025_08()` (wołana po
  `revert_phantom_espp_match_lot_2025_08` w `apply_all()`) domyka konkretnie transzę
  24,42 szt. — **zero zmian** w `lots`/`sale_allocations`/`sales`.
- `integrity.py::_vested_without_lot` — luka realna tylko gdy OBA (`lot_id` I
  `pooled_lot_id`) są `NULL`.
- `reconcile.py::unvested_as_of` — data uwolnienia transzy w puli liczona z
  `acquired_date` lotu wskazanego przez `pooled_lot_id`, tak samo jak dla `lot_id`.
  Skutek: „Transze oczekujące (RSU)" i „Suma (Akcje + RSU)" na `/imports` znów liczone
  (wcześniej „brak danych").
- `tax/grants.py::valuation`/`list_espp`/`list_lti_grouped` — niosą `pooled_lot_id`;
  `/grants` pokazuje badge „wydane w zbiorczym locie" zamiast „niedopasowane —
  prognoza", status „nabyte" zamiast „zaległe — sprawdź wyciąg".
- Sensor MQTT `unvested_qty` — spada o 24,4200 szt. (dotąd zawyżony, ta sama transza
  liczona podwójnie: raz w locie zbiorczym, raz jako „pending").
- `backup.py` — `pooled_lot_id` dopisany do eksportu CSV `vests.csv`.

### Zmieniono
- **Codzienny push tylko dla findingów o wadze `error`.** `statement_mismatch`,
  `unresolved_import_conflict`, `breakdown_not_closed`, `tax_payments_exceed_due`
  (waga `warning`) bywają POPRAWNE i TRWAŁE — zostają widoczne na karcie „Spójność
  danych" (`/dane`) i w `alerts_log`, ale bez pushu na telefon
  (`integrity.py::should_notify`).

### Zbadano (bez zmiany kodu)
- Rozjazd pozycji „Akcje" -1,6118 szt. (waga `warning`, `statement_mismatch:shares`,
  znany z E7) — śledztwo (`docs/PLAN_E9_transza_w_puli.md`) potwierdziło: różnica
  powstała jako JEDNO dyskretne zdarzenie w oknie 2025-01-01→2026-01-01 (rok sprzedaży
  #1), jest stabilna (nie rośnie) od 2026-01-01, i **żadna** z czterech śledzonych
  kategorii uzgodnienia (zakupy ESPP, dywidendy, Withhold-to-Cover Typ A/B) jej nie
  wyjaśnia — wszystkie cztery zgadzają się co do 0,0000 w tym okresie. Przyczyna
  pozostaje nieznaleziona; tolerancja **nie** została podniesiona.

### Zweryfikowano
1340 testów (1110 → 1340, przyrost obejmuje też prace niezwiązane z tym wydaniem),
zero regresji. Weryfikacja Playwright na produkcji po wdrożeniu.

## [0.24.2] - 2026-08-24

Fix znaleziony przy re-imporcie wszystkich 6 wyciągów Computershare (uzgodnienie E7
przeliczone na pełnej historii po raz pierwszy) — ujawnił realny rozjazd pozycji
„Akcje": wyciąg 2 935,5107 vs baza 2 958,3189 (+22,8082 szt.), potwierdzony przez
`integrity.py` na `/dane`.

### Naprawiono
- **`data_fixes.py` — cofnięta błędna naprawa E1 (2026-08-22).**
  `fix_missing_espp_match_lot_2025_08` uznała transzę dopasowania ESPP z grantu
  2024-10-21 (24,42 szt.) za brakującą i dopisała jej osobny lot. To założenie
  było błędne: te akcje BYŁY już policzone w innym locie — Computershare łączy
  w JEDEN wiersz Withhold-to-Cover wszystkie transze dopasowania ESPP, które
  stają się dostępne tego samego dnia (ten sam wzorzec widoczny gdzie indziej w
  danych: 2024-08-29, cztery transze pod jednym wierszem). Dowód arytmetyczny:
  suma 50% dopasowania sześciu zakupów ESPP odblokowanych 2025-08-28 =
  101,396666 — zgadza się z realną wartością wyciągu (101,396662, lot
  `vested_release:2025-08-28:3.71:101.396662`, już poprawnie zaimportowany) co
  do 0,000004. Grant 2024-10-21 to ostatni z tych sześciu zakupów — dokładnie
  ta kwota, którą naprawa E1 uznała za brakującą. Zgodne z istniejącym testem
  pakietu (`test_reconcile_vesting_resolves_exactly_the_provable_tranches`),
  który dla tej samej transzy 24,42 asercjuje `pending` — naprawa E1 była więc
  rozbieżna z własnymi testami od początku.

  Nowa `revert_phantom_espp_match_lot_2025_08()` (wołana zamiast starej naprawy
  w `apply_all()`) usuwa fantomowy lot, cofa transzę na `pending`/`lot_id=NULL`
  i przelicza FIFO sprzedaży #1 bez tego lotu — suma alokacji zostaje 784,0
  szt., zmienia się tylko rozkład na loty. `reported_cost_pln`/
  `reported_revenue_pln` (nadpisania PIT-38) nietknięte — naprawa dotyczy
  wyłącznie śladu audytowego w `lots`/`vests`/`sale_allocations`. Skutek
  widoczny na Stanie konta: bieżący stan akcji spada o 23,29 szt. (fantomowe
  akcje, które nigdy realnie nie istniały). 6 nowych testów regresyjnych
  (`tests/test_data_fixes.py`).

## [0.24.1] - 2026-08-23

Fix znaleziony przy weryfikacji produkcyjnej 0.24.0 (Playwright, tego samego dnia).

### Naprawiono
- **`breakdown.py` — podwójne zaokrąglanie w `portfel.restricted`,
  `portfel.cost_basis`, `portfel.dividends_net`, `wyplata.forfeit`.**
  Składniki rozbicia były zaokrąglane do grosza OSOBNO, PRZED zsumowaniem
  — na koncie z jednym lotem/wpłatą (testy) to się nie ujawniało, ale na
  koncie z wieloma lotami/dywidendami suma osobno zaokrąglonych
  składników dryfowała o 1-2 grosze od kwoty zbiorczej (liczonej raz, na
  całej sumie). Efekt na produkcji: `/dane` zgłaszał 2 findingi
  `breakdown_not_closed:*`, a dwa z 20 śladów renderowały się bez
  rozwinięcia — **strona nie padła** (dokładnie zaprojektowana
  degradacja), ale ślad był niedostępny dla akurat tych dwóch kwot.
  Naprawa: `Component.value` przekazywany nieprzycięty,
  `close_sum()`/`close_formula()` zaokrąglają raz, na końcu — zgodnie z
  tym, jak liczona jest kwota zbiorcza. Dwa nowe testy regresyjne (7
  lotów, 9 dywidend) łapiące dokładnie ten wzorzec.

## [0.24.0] - 2026-08-23

Krok E8 roadmapy v3 (`docs/ROADMAP_V3.md`, `docs/PLAN_E8_slad.md`) — ślad
„skąd ta liczba", ostatni etap roadmapy v3. Rozciąga zaufanie do liczb
(E1/E2 niezmienniki, E7 uzgodnienie z wyciągiem) na **codzienne ekrany**:
Stan konta i kalkulator wypłaty. 20 kwot klikalnych, każda rozwija się w
tabelę składników + formułę + źródło w bazie.

**Odstępstwo od litery planu, ustalone przed implementacją:** nowy moduł
najwyższego poziomu `breakdown.py`, nie rozszerzenie `tax/trace.py` —
`tax/` to beton, a rozbicia komponują sześć modułów naraz (portfolio/cash/
advisor/grants/pit38/whatif), czyli leżą NAD silnikami. `tax/trace.py`
pozostaje nietknięty i jest stąd konsumowane (`fx_derivation`).

**Ustalenie empiryczne sprzed implementacji:** „który wiersz PDF" nie ma
klucza obcego — `lots`/`vests`/`dividends` mają `source`/`natural_key`
(tożsamość wiersza wyciągu), nazwa pliku dochodzi tylko przez dopasowanie
w `statement_snapshots` (E7). Na produkcji ten indeks jest dziś pusty
(importy sprzed 0.23.0) — ślad pokazuje `natural_key` zawsze i jawne „plik
wyciągu nieznany" zamiast pustego pola, wypełni się przy re-imporcie.

### Dodano
- **`breakdown.py`** (nowy moduł, model odczytu, zero zapisu) —
  `Source`/`Component`/`Breakdown` (kształt wspólny dla wszystkich 20
  śladów), `close_sum()`/`close_formula()` (dwa domykacze: składniki
  SUMUJĄ się do kwoty, albo kwota jest WYNIKIEM FORMUŁY nad składnikami —
  oba rzucają `BreakdownNotClosedError` przy rozjeździe > 1 grosz, resztę
  ≤ 1 gr doklejają jako jawny składnik „zaokrąglenie"), `BreakdownCtx`
  (cache lotów + indeks `natural_key → plik wyciągu`, budowany raz na
  żądanie), `provenance()` (noga „skąd w bazie" — `source`/`natural_key`
  zawsze, plik wyciągu gdy dopasowany).
- **`withdrawal_traces()`** — 9 śladów na `/wyplata`: ilość akcji (wynik
  bisekcji, oznaczony jako taki — nie udaje sumy), brutto, przychód,
  koszt FIFO, dochód roku, wykorzystana strata, podatek, na rękę,
  przepadek dopasowania ESPP. Rozjazd pojedynczego śladu jest po cichu
  pomijany (kwota renderuje się jak dziś) — inputy zależą od formularza
  (cena/data), nie ma ustalonego zestawu do powtórzenia poza żądaniem.
- **`account_traces()`** — 11 śladów na `/`: wartość całkowita/wolne/
  z ograniczeniem/zablokowane, koszt bazowy, niezrealizowany P&L,
  całkowity zwrot, dywidendy netto, saldo u brokera, wpływy ze sprzedaży,
  podatek do zapłaty. Rozjazdy są ZBIERANE (nie tylko pomijane) i
  zgłaszane dalej do `integrity.py`.
- **`_macros.html::traced()`/`trace_body()`** — serwerowe `<details>`
  (zero nowego JS — klawiatura/czytnik ekranu/dotyk działają od razu, w
  odróżnieniu od dzisiejszego `<abbr title="…">` na `/pit38`/`/sales`,
  niedostępnego na telefonie). `bd is none` renderuje zawartość bez
  zmian — degradacja przy braku danych albo złapanym rozjeździe.
- **`integrity.py::breakdown_not_closed`** (warning) — powtarza wywołanie
  `account_view()` i zgłasza każdy zebrany rozjazd na karcie „Spójność
  danych" (`/dane`).
- **7 kwot dodatkowo teraz widocznych wprost** na `/wyplata` (Przychód,
  Dochód roku) — wcześniej liczone wewnętrznie, nigdy nie pokazywane jako
  osobna liczba; teraz mają własny kafelek i własny ślad.

### Kryteria dotrzymane
`git diff --stat` nie dotyka `tax/`. Wszystkie istniejące asercje
`test_web_account.py`/`test_web_wyplata.py` (bajtowa identyczność starych
kwot) przechodzą bez zmiany. 1296+ testów zielono. Zero migracji — jedyny
etap roadmapy v3 bez zmiany schematu.

## [0.23.0] - 2026-08-23

Krok E7 roadmapy v3 (`docs/ROADMAP_V3.md`, `docs/PLAN_E7_uzgodnienie.md`) —
uzgodnienie z wyciągiem Computershare, rozszerzone z jednej liczby (Shares
vs `SUM(qty_remaining)`) na pełną tabelę pozycji, liczoną przy imporcie
**i na żądanie** z zapisanego snapshotu, bez ponownego wgrywania PDF.

**Ryzyko centralne, rozwiązane przed czymkolwiek innym:** dawne
`reconcile_holdings` porównywało wyciąg z BIEŻĄCYM stanem bazy — działało
tylko dlatego, że odpalało się wyłącznie w momencie importu najnowszego
pliku. Przeliczanie na żądanie wymagało odtworzenia stanu bazy NA DZIEŃ
wyciągu, inaczej każda sprzedaż/import późniejszy dawałby fałszywą
niezgodność.

### Dodano
- **`reconcile.py`** (nowy moduł, model odczytu) — `shares_as_of()` i
  `unvested_as_of()` odtwarzają stan akcji/transz NA DZIEŃ D z append-only
  logu `lots`/`sale_allocations`/`vests`, nie z bieżącego stanu. Klucz
  rekonstrukcji transz: `vests.lot_id` (data realnego uwolnienia), nie
  `vests.status` (stan bieżący bez znacznika czasu). Zapytanie-strażnik
  wykrywa dane sprzed kroku 19 (alokacja przypięta do lotu z przyszłości
  względem sprzedaży) → `no_data`, nigdy błędna liczba. Tolerancja dla
  pozycji „Akcje" liczona z danych (liczba lotów `holdings_snapshot`),
  nie trzymana jako stała ±2,0.
- **`reconcile.reconcile()`** — silnik uzgodnienia, 8 pozycji: Akcje,
  Transze oczekujące (RSU), Suma, Transze — wiersze (dopasowanie per
  `natural_key`), Dywidendy w okresie, Zakupy ESPP w okresie, Sprzedaże
  Withhold-to-Cover niepotwierdzone (informacyjna), Gotówka u brokera
  (zawsze `no_data` — wyciąg Computershare nie zawiera sekcji salda
  gotówkowego, potwierdzone empirycznie na 6 realnych wyciągach). Każda
  pozycja: wartość z wyciągu, wartość z bazy, różnica, tolerancja,
  status `ok`/`mismatch`/`no_data`.
- **Migracja v12 — `statement_snapshots`** — parsowane liczby z każdego
  importu (`statement_snapshot()`, nowy `parse_restricted_units_total()`
  symetryczny do `parse_shares_total()`), zapisane jako JSON pod
  uzgodnienie na żądanie. Dopisana do `backup.py::_CSV_TABLES`.
- **`views/imports.py`** (nowy) — domyka jedyną lukę po refaktorze E3
  (`/imports` miało logikę inline w trasie).
- Karta **„Uzgodnienie z wyciągiem"** na `/imports` — tabela pozycji z
  kolorowaniem zgodne/rozjazd/brak danych, rozwinięcie wierszy
  rozbieżnych; dedykowany renderer konfliktu `entity_type='balance'`
  (zamiast generycznego `k: v`).
- Jednolinijkowy status uzgodnienia na Stanie konta (`/`) — data wyciągu +
  liczba rozjeżdżających się pozycji, link do `/imports`; „brak wyciągu do
  porównania" gdy nic jeszcze nie zaimportowano (nigdy „niezgodność").
- Dwa nowe niezmienniki w `integrity.py`: `allocation_predates_its_lot`
  (error — ten sam strażnik dat co w `reconcile.py`, teraz widoczny też
  na karcie „Spójność danych" i w nocnym alarmie) i `statement_mismatch:*`
  (warning, jeden per rozjeżdżająca się pozycja; zero findingów, gdy nie
  wgrano jeszcze żadnego wyciągu).

### Zmieniono
- **`importers/computershare_pdf.py::reconcile_holdings`** przepięte na
  orkiestrację nad `reconcile.reconcile()`. Konflikt `entity_type='balance'`
  powstaje teraz, gdy KTÓRAKOLWIEK pozycja uzgodnienia ma status `mismatch`
  (dawniej wyłącznie liczba akcji) — rozszerzenie zgodne z zapowiedzią w
  `ROADMAP_V3.md` §E7, nie regresja. `existing_json`/`incoming_json`
  zachowują stare klucze dla wstecznej zgodności (m.in. kreator strat
  liczy istnienie konfliktu `balance`, nie jego kształt) i dokładają pełną,
  zserializowaną listę pozycji pod kartę na `/imports`.

### Weryfikacja
1283 testy zielono (+74 od 0.22.1: `reconcile.py`, `views/imports.py`,
migracja v12, rozszerzenia `integrity.py`/`views/account.py`), kryterium
twarde zachowane — wszystkie 5 istniejących testów `reconcile_holdings`
przechodzi BEZ zmiany ani jednej asercji (jak w E3). Znalezisko przy
weryfikacji na lokalnej, bramkowanej próbce 6 realnych wyciągów: tolerancja
liczona z danych jest ciaśniejsza niż dawna płaska ±2,0 i odsłania realny,
drobny rozjazd (~1,6 akcji), który stara tolerancja po cichu pochłaniała —
zamierzone zaostrzenie, nie regresja.

## [0.22.1] - 2026-08-23

Poprawka znaleziona w weryfikacji produkcyjnej 0.22.0, tuż po aktualizacji
przez Supervisor: `GET /api/preview/wyplata` zwracał gołe 500 zamiast
podglądu.

**Root cause (potwierdzony logiem Supervisora, nie zgadywany):** `NBP zwraca
HTTP 400 dla dat PRZYSZŁYCH` — udokumentowane już w docstringu
`fx_nbp.py`, ale nigdy nie miało konsekwencji, dopóki żaden kod nie pytał
NBP o kurs na dzień przyszły. Karta „Kiedy sprzedać" (`advisor.py::
optimize_sale_timing`, krok 26/0.11.0) **zawsze** liczy scenariusz „2
stycznia następnego roku" — czyli data ZAWSZE w przyszłości względem
dzisiaj. Silnik łapał już `InsufficientLotsError`/`CostBasisMissingError`
dla tego scenariusza, ale NIE `QuoteProviderError` z żywego NBP — więc
karta „Kiedy sprzedać" na `/plan` była w praktyce zepsuta w produkcji od
0.11.0 (nigdy wcześniej nie zauważone, bo testy mockują `fx_nbp.rate_for_event`
na stały kurs niezależny od daty). `/wyplata` (0.22.0) odziedziczyło ten sam
błąd przez `withdrawal_view()`, które woła `optimize_sale_timing()` dla
karty porównania z 2 stycznia — i to jego pierwsze realne uderzenie w
produkcyjny NBP ujawniło usterkę.

**Naprawiono:**
- `advisor.py::optimize_sale_timing._scenario()` łapie teraz też
  `providers.base.QuoteProviderError` — scenariusz niedostępny (kurs NBP
  nieosiągalny) zwraca `None`, jak pozostałe dwa wyjątki, zamiast wywalać
  całą funkcję. Naprawia kartę „Kiedy sprzedać" na `/plan`.
- **Drugie, poważniejsze znalezisko przy tej samej okazji:** `views/withdrawal.py::
  withdrawal_view()` (oba kierunki kalkulatora, nie tylko karta porównania)
  łapie teraz `QuoteProviderError` z jawnym komunikatem PL — bez tej poprawki
  wybranie w kalkulatorze daty sprzedaży wystarczająco odległej w przyszłości
  (czyli DOKŁADNIE scenariusz „ile wypłacę w listopadzie", nazwany wprost jako
  cel projektu w `docs/ROADMAP_V3.md`) wywalałoby `/wyplata` gołym 500, nie
  tylko jego pomocniczą kartę. Złapane PRZED pokazaniem użytkownikowi, przy
  weryfikacji na żywych danych produkcyjnych.

Dwa nowe testy regresyjne symulują realny `QuoteProviderError` z HTTP 400,
bez zależności od żywego NBP. 1209 testów zielono. Zweryfikowane na
produkcji przez `ha_manage_app` proxy: `/wyplata` i `/api/preview/wyplata`
zwracają 200 z pełnym wynikiem dla dzisiejszej daty; data w przyszłości poza
zasięgiem NBP zwraca czytelny komunikat błędu, nie 500.

## [0.22.0] - 2026-08-23

Krok E6 roadmapy v3 (`docs/ROADMAP_V3.md`) — kalkulator wypłaty, dwukierunkowy.
Nowa strona `/wyplata`: „Potrzebuję X zł netto" → ile akcji sprzedać, z
których lotów, jaki podatek, co przepada; albo „Mam N akcji" → brutto,
opłaty, koszt FIFO, podatek, na rękę, przepadek. Jedyna nowa matematyka
całej roadmapy v3 — reszta etapów (E1–E5) składała wyłącznie istniejące
klocki.

### Dodano
- **`tax/whatif.py::solve_for_net()`** — bisekcja po ilości akcji nad
  istniejącym `_plan_fifo`, żeby znaleźć ile sprzedać dla zadanej kwoty
  netto. Model ROCZNY: dochód tej sprzedaży + zrealizowany dochód roku −
  strata z lat ubiegłych (ta sama zasada co porównanie dat na Planie), nie
  uproszczony podatek pojedynczej sprzedaży. Zero zapytań do bazy per
  iterację — kurs NBP, dochód roku i dostępna strata pobrane raz przed
  pętlą. Cel nieosiągalny dostępnymi lotami albo brak zbieżności w limicie
  iteracji podnosi `TargetUnreachableError` zamiast zwrócić przybliżenie po
  cichu.
- **`tax/whatif.py::annual_net_for_quantity()`** — „na rękę" modelem
  rocznym dla ZNANEJ ilości akcji; wywoływana zarówno przez finalny krok
  `solve_for_net()` (kierunek „X zł netto"), jak i wprost przez kierunek
  „N akcji" — oba kierunki kalkulatora kończą w tej samej funkcji, zero
  drugiej kopii matematyki.
- **`tax/whatif.py::annual_tax_breakdown()`/`_annual_tax()`** — wspólny
  silnik podatku rocznego, wydzielony z dwóch osobnych kopii, które dotąd
  żyły w `advisor.py::optimize_sale_timing()` i `exit_plan()`. Refaktor bez
  zmiany zachowania — oba konsumenci przepięte, zero zmiany liczb.
- **`views/withdrawal.py::withdrawal_view()`** — jeden kształt wyniku dla
  obu kierunków (brutto, koszt FIFO, podatek, na rękę, przepadek ESPP,
  koncentracja przed/po, porównanie z 2 stycznia, ślad FIFO do numeru
  tabeli NBP). Przepadek pokazywany OSOBNO od kwoty „na rękę" — utrata akcji
  to nie przepływ gotówki (ta sama zasada co gotówka↔przychód podatkowy z
  0.20.0).
- **`/wyplata`** (`web/routes_plan.py`) — `GET /wyplata`,
  `GET /api/preview/wyplata` (podgląd na żywo, ten sam mechanizm
  `NT.initFormPreview` co Plan). Nowa pozycja „Wypłata” w grupie nawigacji
  „Portfel”, zaraz po „Plan”. Przycisk „Policz wypłatę” na Stanie konta
  przełączony z `/plan` na `/wyplata`.
- **Opłata brokera ożywiona** — `broker_fee_pct` z Ustawień (istniał od
  dawna, ale nie miał ani jednego konsumenta) domyślnie wypełnia pole opłaty
  w kalkulatorze, edytowalne ręcznie per wyliczenie.

### Naprawiono
- **Przepadek dopasowania ESPP zawyżony dla przyszłej daty sprzedaży** —
  `advisor.forfeit_for_quantity(today=<przyszłość>)` liczył lot jako w
  pełni ograniczony nawet gdy do tej daty realnie zdążyłby się uwolnić
  (`restricted_own_lots()` filtruje po fakcie z bazy `vests.status`, nie po
  porównaniu dat). Naprawia scenariusz „2 stycznia” na `/plan` — wydzielone
  jako `advisor._effective_match_rates()` i przepięte w `forfeit_for_quantity`
  oraz `exit_plan` (który już miał ten cutoff, tylko inline i osobno).
- **`/plan?timing_qty=…` przy niewystarczających lotach rzucał gołe 500**
  (dług zgłoszony przy refaktorze 0.19.0) — `views/plan.py::timing_scenario`
  łapie teraz `InsufficientLotsError`/`CostBasisMissingError`, jak
  `exit_scenario` już robił dla planera wyjścia.

### Weryfikacja
1207 testów zielono (+25 od 0.21.1: `tax/whatif.py`, `views/withdrawal.py`,
`views/plan.py`, `web/routes_plan.py`), `test_tax_*.py`/`test_advisor.py`
(beton) bez zmiany asercji w kroku refaktoru. Kryteria twarde roadmapy:
`solve_for_net(X)` → `annual_net_for_quantity(wynik)` w granicach ±1 zł od
X; wynik nigdy nie przekracza dostępnej ilości akcji; brak zbieżności
zwraca jawny błąd. Playwright na 390 px i 1920 px: `/wyplata` (oba
kierunki), `/` (nowy link), `/plan` (regresja po naprawie przepadku i
obsłudze błędu) — screenshot i konsola bez błędów.

## [0.21.1] - 2026-08-22

Poprawka etykiety nawigacji z 0.21.0, znaleziona w weryfikacji Playwright na
żywo tuż po aktualizacji przez Supervisor: 6 pozycji top-level (nowe „Stan
konta"/„Rynek" + 3 grupy + „Ustawienia", dawniej 5) na 390px zawija pasek do
dwóch linii nawet po skróceniu etykiety do **„Konto"** — sam wzrost liczby
pozycji, nie długość tekstu, przesuwa próg zawijania. **To NIE regresja**:
`.nav-links` ma `flex-wrap: wrap` od kroku 28.6, a `NT.initStickyNavOffset()`
istnieje właśnie po to, by zmierzyć realną (także zawiniętą) wysokość `.nav`
— zweryfikowane Playwright, sticky pasek nie zachodzi na zawinięty wiersz,
zero błędów konsoli. Twardy wymóg roadmapy („Rynek" jednym kliknięciem, nie
schowany w grupie) jest spełniony niezależnie od liczby linii paska. Etykieta
skrócona z „Stan konta" na „Konto" i tak zostaje (mniej tekstu = mniej
przypadków zawijania na jeszcze węższych ekranach) — zmiana kosmetyczna, nie
naprawa. Strona sama (`<h1>`, `<title>`) i README zostają przy pełnej nazwie
„Stan konta".

## [0.21.0] - 2026-08-22

Krok E5 roadmapy v3 (`docs/ROADMAP_V3.md`) — ekran „Stan konta" zastępuje
pulpit. `/` odpowiada teraz na „jaki jest mój stan": akcje (pozycja + trzy
kubełki wolne/z ograniczeniem/zablokowane), gotówka i podatek (`cash.ledger()`
z 0.20.0), najbliższe zdarzenia, wejście do symulacji sprzedaży. Dawny pulpit
rynkowy (kurs, wykres, sentyment, rekomendacja AI, prognozy) przeniósł się na
**`/rynek`** — świadome odstępstwo od pierwotnej litery roadmapy „bez zmian w
treści": karta Portfel zostałaby zdublowana na obu ekranach, więc migruje w
całości na Stan konta. **Zero nowej matematyki finansowej** — złożone
wyłącznie z istniejących klocków (`views/` z E3, `cash.ledger()` z E4).

### Dodano
- **`account_events.py::upcoming_events()`** — cztery MOŻLIWE źródła
  (vesting, dywidenda, koniec restrykcji ESPP, termin PIT-38) złożone w jedną
  oś czasu posortowaną po dacie. Funkcja czysta (ten sam wzorzec co
  `dashboard_insights.py`): liczy wyłącznie odstęp w dniach i formatuje, zero
  matematyki finansowej. Zdarzenie przeterminowane NIE znika po cichu —
  pokazuje się z ujemnymi dniami.
- **`views/account.py::account_view()`** — składanie danych dla `/`: te same
  wywołania portfelowe w tej samej kolejności co dawny `views/dashboard.py`
  (zero zmiany liczb), plus kompozycja `cash.ledger()` i
  `dividend_outlook.calendar()`.
- **`/`** (`web/routes_konto.py`, nowy moduł) — `GET /` → `account_get`,
  `templates/account.html`. Karty: Portfel (przeniesiona 1:1 z dawnego
  pulpitu), Gotówka i podatek (skrót `/gotowka`+`/pit38`), Najbliższe
  zdarzenia, „Ile wypłacę?" (link do `/plan` — podmiana na `/wyplata` w E6),
  „Dziś warto wiedzieć", Zapytaj asystenta.

### Zmieniono
- **`views/dashboard.py` → `views/market.py`** (`git mv`, `dashboard_view` →
  `market_view`) — zostaje wyłącznie część rynkowa: kurs, benchmark, AI,
  prognozy, alerty.
- **`templates/dashboard.html` → `templates/market.html`** — karty Portfel /
  „Dziś warto wiedzieć" / Zapytaj asystenta usunięte (przeniosły się na Stan
  konta), tytuł „Rynek — Nokia Tracker".
- **Nawigacja** (`templates/base.html`) — jeden płaski link „Pulpit" → dwa
  płaskie linki „Konto" (Stan konta) i „Rynek" — etykieta „Stan konta"
  zawijała pasek na 390px (6 pozycji zamiast dawnych 5), skrócona po
  weryfikacji Playwright.
- Endpoint `dashboard` zniknął — zastąpiony przez `account_get` (`/`) i
  `rynek_get` (`/rynek`). Zaktualizowane wszystkie 4 referencje
  (`base.html`, `news.html`, `routes_ai.py::analyze_now`).

### Zweryfikowane
1165 testów zielono (+19 wobec 0.20.0: `account_events.py` — 13,
`views/account.py` — 5, plus konsolidacja przy podziale `test_web_dashboard.py`
na `test_web_market.py`/`test_web_account.py`). `test_tax_*.py` (beton) bez
ani jednej zmiany. Po drodze złapany i naprawiony hazard własnego kopiowania:
gubiący się `cur_block()` dla kubełka „Zablokowane" (kwota PLN/EUR nie
renderowała się w ogóle) — złapany przez test przeniesiony bez zmiany
asercji, nie przez nowy test.

## [0.20.0] - 2026-08-22

Krok E4 roadmapy v3 (`docs/ROADMAP_V3.md`) — księga gotówki. Nowa strona
`/gotowka`: saldo u brokera, wpływy ze sprzedaży, podatek PIT-38 należny vs
zapłacony, dywidendy osobno jako bezgotówkowe. Model odczytu nad
istniejącymi tabelami — **zero nowej matematyki podatkowej**, `tax/`
nietknięte.

### Dwa ustalenia empiryczne, które zmieniły zakres etapu vs pierwotna roadmapa
- **Wyciąg Computershare nie zawiera salda gotówkowego** — sprawdzone na
  realnym PDF (9 stron): sekcja „Assets by type” ma wyłącznie
  `Shares`/`Restricted stock units`, zero wystąpień `Cash`/`Balance`. Zapowiadany
  „auto-import salda" odpadł — `broker_cash` jest wyłącznie ręczne, jako
  szereg odczytów z wiekiem (nie jedna nadpisywana wartość).
- **Wszystkie dywidendy w produkcji są DRIP** (reinwestowane natychmiast w
  nowy lot). `net_received_eur` nigdy nie ląduje jako gotówka na koncie —
  strona pokazuje je osobno, jawnie oznaczone „bezgotówkowe”, z zerowym
  wkładem do salda.

### Dodano
- **`cash.py`** — `sale_proceeds()`, `dividend_flow()`, `tax_liability()`,
  `broker_balance()`/`broker_history()`/`record_broker_balance()`,
  `add_tax_payment()`/`delete_tax_payment()`, `ledger()`. Trzy rozjazdy
  gotówka↔podatek nazwane wprost w docstringu i pokryte testem: opłaty i
  kurs (`sale_proceeds()` czyta `sales.revenue_pln`, nie przelicza
  `quantity*price_eur` — zgubiłoby override „Sale Proceeds” z
  Withhold-to-Cover Typ B), deklaracja vs wpływ (`reported_revenue_pln`
  celowo ignorowane), moment/DRIP (dywidenda reinwestowana = zerowy
  przepływ gotówki mimo bycia przychodem podatkowym).
- **Migracja v11** — tabele `tax_payments` (PIT-38 zapłacone: rok, data,
  kwota, notatka) i `broker_cash` (`UNIQUE(as_of_date, currency)` jako
  UPSERT — poprawka odczytu z tego samego dnia nadpisuje, nie duplikuje).
- **`views/cash.py::cash_view()`** — składanie danych dla `/gotowka`, wg
  kontraktu warstwy `views/` z E3 (zero zapisu).
- **`/gotowka`** (`web/routes_podatki.py`) — `GET /gotowka`,
  `POST /gotowka/saldo`, `POST /gotowka/podatek`,
  `POST /gotowka/podatek/<id>/usun`. Nowa pozycja w grupie nawigacji
  „Podatki”.
- **`backup.py`** — `tax_payments`/`broker_cash` dopisane do `_CSV_TABLES`
  (dane ręczne, nieodtwarzalne z zewnętrznego źródła — ten sam powód co
  `dividend_schedule` z v10).
- **`integrity.py`** — nowy niezmiennik `tax_payments_exceed_due`: suma
  wpłat podatku za rok istotnie większa niż wyliczone `total_due_pln` →
  prawdopodobna literówka albo realna nadpłata do odzyskania.

### Znane, świadomie nienaprawione
`importers/computershare_pdf.py::parse_withhold_to_cover` paruje `taxes_eur`
(podatek potrącony u źródła przy Withhold-to-Cover), ale
`imports_confirm_sale` go nie przekazuje do `record_sale` — nie ma gdzie
wylądować w schemacie. Pierwsza zaimportowana sprzedaż typu B zawyży
wyliczony wpływ gotówkowy o kwotę potrącenia. Naprawa dotyka `tax/`, więc
odłożona jako osobna pozycja backlogu.

### Weryfikacja
Testowe pokrycie: `tests/test_cash.py` (19 testów), `tests/test_web_cash.py`
(9 testów), migracja + `backup.py`/`integrity.py` rozszerzone. Test liczbowy
na eksporcie produkcyjnym (2026-08-22): wpływy ze sprzedaży 2025 =
**17 596,49 PLN** (jedyna sprzedaż w bazie), wkład dywidend do gotówki =
**0,00 EUR** przy 14 wypłatach (6 realnych, wszystkie DRIP). `test_tax_*.py`
(beton) zielono bez zmian.

## [0.19.0] - 2026-08-22

Krok E3 roadmapy v3 (`docs/ROADMAP_V3.md`) — refaktor `web.py`. **Zero zmian
widocznych dla użytkownika** — to jest wyłącznie porządkowanie kodu, warunek
wstępny dla E5 („Stan konta"). Każda strona, każda liczba, każdy formularz
działa identycznie jak w 0.18.0.

### Zmieniono (wewnętrznie, bez wpływu na UI/dane)
- **`web.py` (1814 linii, 47 tras w jednej funkcji `create_app()`) → pakiet
  `web/`** — 9 modułów tras (`routes_rynek`, `routes_portfel`,
  `routes_dywidendy`, `routes_podatki`, `routes_plan`, `routes_dane`,
  `routes_ai`, `routes_ustawienia`) rejestrowanych funkcjami
  `register_*_routes(app, ctx)`. Celowo nie prawdziwe Blueprinty — zmieniłyby
  nazwy endpointów (`dashboard` → `portfel.dashboard`), co po cichu
  wywaliłoby nawigację (`templates/base.html` rozwiązuje nazwy endpointów
  dynamicznie z danych, nie z literałów widocznych dla grepa).
- **Nowa warstwa `nokia_tracker/views/`** — obliczenia wyniesione z tras
  (`dashboard`, `wyniki`, `sales`, `dividends`, `pit38` waterfall,
  `plan`/preview-y) do funkcji `conn → dict`, wywoływalnych spoza Flaska.
  Największa ekstrakcja: `/wyniki` (~105 linii logiki wyniesione z trasy).
- **Deduplikacja:** preambuła „instrumenty + ostatnia cena/kurs", powielona
  w ośmiu miejscach w trzech różnych wariantach, → `views/market_context.py`.
  Silnik `/plan` i trojaczek `/api/preview/{espp,sale-timing,exit-plan}` →
  `views/plan.py` (dzielone tylko wywołanie silnika + obsługa błędu;
  parsowanie/walidacja formularza zostały w trasach, bo się różnią między
  HTML a JSON).
- **Naprawiony przy okazji:** `Flask(__name__)` w pakiecie liczy inny
  `root_path` niż w module — bez jawnego `template_folder`/`static_folder`
  statyki (`app.css`, `app.js`) przestałyby się serwować cicho (żaden istniejący
  test tego nie łapał).
- **`exports/pit38.py`** — serializacja CSV/XLSX wyodrębniona z tras (czysta
  funkcja `report → bytes`, nie „widok").
- **`tests/test_web.py` (2453 linie, 182 testy) → 12 plików**
  `tests/test_web_<domena>.py`, wspólna fixture `client` w `conftest.py`.

### Dodano
- **Test rozwiązywalności `url_for`** (`tests/test_web_routing.py`) — łapie
  literały `url_for()` w szablonach *i* Pythonie, oraz gołe nazwy endpointów w
  słowniku `NAV_GROUPS` nawigacji (niewidoczne dla grepa, pękają dopiero przy
  renderze) przez faktyczne wyrenderowanie każdej strony.

### Weryfikacja
1103 testów sprzed refaktoru zielono **bez zmiany ani jednej asercji** (1110
po doliczeniu 6 nowych testów rozwiązywalności endpointów). `git diff --stat`
nie dotyka `templates/` ani `static/`. `test_tax_*.py` (beton) zielono.

### Znane, świadomie nienaprawione
`/plan?timing_qty=…` przy niewystarczających lotach rzuca
`InsufficientLotsError` niezłapany → gołe 500 (dotyczy dziś obu tras, HTML i
JSON — to preistniejący stan, nie regresja tego refaktoru). Naprawa zmienia
zachowanie, więc odłożona do E6 (kalkulator wypłaty dotyka tej samej logiki).

## [0.18.0] - 2026-08-22

Krok E1+E2 nowej roadmapy (`docs/ROADMAP_V3.md`) — refaktor + księga gotówki +
kalkulator wypłaty, zaplanowanej po wywiadzie z użytkownikiem, który przedefiniował
cel projektu: nie warstwa analityczna (XIRR/Sharpe/atrybucja), tylko jedno wiarygodne
miejsce ze stanem konta i szybki kalkulator "ile wypłacę". E1 (audyt bazy produkcyjnej,
przez eksport ZIP + Playwright) znalazł jeden prawdziwy błąd danych, nie szum.

**Widoczna zmiana:** nowa karta „Spójność danych” na `/dane` — pokazuje wynik nocnego
kontrolera niezmienników (dotąd niewidoczny mechanizm).

### Naprawiono (dane produkcyjne)
- **Brakujący lot dopasowania ESPP z grantu 2024-10-21 (24,42 szt., vest 2025-08-01),
  386 dni przeterminowany.** `reconcile_vesting()` (tax/grants.py) celowo nie zgaduje
  dopasowania bez dokładnego trafienia ilością — ten lot nigdy nie został zaimportowany,
  więc nie miał czego dopasować. Zrekonstruowany z ceny/kursu sąsiednich lotów tej samej
  paczki vestingu (2025-08-28, 3,71 EUR, NBP 4,2639) — wzorzec potwierdzony na
  wszystkich innych paczkach w bazie. Naprawa przelicza też FIFO jedynej zarejestrowanej
  sprzedaży (#1, 2025-10-27) przez `_plan_fifo` (ta sama funkcja co silnik) — bez tego
  lotu sprzedaż sięgała 1,13 akcji za dużo do droższego, późniejszego lotu.
  **Zadeklarowany PIT-38 tej sprzedaży ma nadpisanie `reported_cost_pln`/
  `reported_revenue_pln` (krok 20) i się nie zmienia** — naprawiony jest tylko ślad
  audytowy w `lots`/`sale_allocations`, na którym opierają się przyszłe analizy
  (koncentracja, plan sprzedaży, przyszły „stan konta"). `nokia_tracker/data_fixes.py`
  — jednorazowa, idempotentna, wołana przy każdym starcie.

### Dodano
- **`integrity.py`** — 9 niezmienników spójności danych z audytu E1 (qty_remaining,
  suma alokacji sprzedaży, referencje vestów, konflikty importu, arytmetyka dywidend,
  kursy NBP, limity strat z lat ubiegłych) + nowy `stale_pending_vest` (transza
  `pending` przeterminowana >60 dni bez lotu — dokładnie to, co złapało powyższy błąd;
  oryginalna lista z E1 tego nie łapała, bo sprawdzała tylko `status='vested'`).
- Nocny job (main.py, 6:35, po reconciliation vestingu o 6:30) — alert per znalezisko
  przez istniejący `alerts.py::allow_fire`/`log_fired`, żeby cron nie spamował tego
  samego powiadomienia codziennie.
- Karta „Spójność danych" na `/dane`, obok istniejącej „Stan systemu".

### Zweryfikowano
1103 testy (1065 → 1103), zero regresji. `test_tax_*.py` zielony przed i po naprawie
danych. Naprawa zweryfikowana na kopii eksportu produkcyjnego (dry-run, nie na żywej
bazie) przed wydaniem: `integrity.check_all()` 1 → 0 znalezisk, suma alokacji sprzedaży
nadal = 784 szt., `reported_cost_pln`/`reported_revenue_pln` nietknięte.

**Uwaga do E7 (uzgodnienie z wyciągiem, kolejny krok roadmapy):** ta naprawa dodaje
+24,42 szt. do sumy portfela (matematyczna konieczność — nowy lot istnieje, nic innego
się nie zmienia). Powiększa to widoczny rozjazd z wyciągiem Computershare z audytu E1
(z -1,61 do +22,81 szt.) — nie dlatego, że ta naprawa jest błędna (sprawdzona testami
i dry-runem), tylko dlatego, że oryginalny rozjazd #10 był większy niż widać było na
pierwszy rzut oka. Do zbadania systematycznie w E7, nie w tym kroku.

## [0.17.3] - 2026-08-20

`/simplify` code-quality pass na diffie 0.17.2 (reuse/simplification/efficiency/altitude,
4 agenty równolegle). Trzy z czterech kątów były czystymi porządkami bez zmiany zachowania;
altitude znalazł prawdziwy defekt, który 0.17.2 zostawiło: fakt „`dividends.pay_date` nie
jest unikalny" był nauczony ręcznie w trzech miejscach i nigdzie zapisany współdzielenie —
jeden konsument nigdy się go nie nauczył.

**Widoczna zmiana:** sekcja G PIT-38 (`/pit38`, eksport CSV/XLSX, asystent czatu) pokazywała
**5 dywidend za 2026 zamiast 4** — `dividend_count` liczyło wiersze `dividends`, nie wypłaty.
Kwoty (`gross_pln`, podatki) były poprawne, bo są addytywne/liniowe — zła była wyłącznie
liczba. To korekta, nie regresja.

### Naprawiono
- **`tax/pit38.py::_section_g()` — `dividend_count` liczy WYPŁATY, nie wiersze
  `dividends`.** Ta sama przyczyna co 0.17.2 (Computershare drukuje osobny wiersz na każdy
  koszyk planu ESPP/LTI tej samej wypłaty), ale ten konsument nie przeszedł przez fix
  0.17.2, bo czytał `dividends` bezpośrednio.

### Zrefaktoryzowano (bez zmiany zachowania)
- **Nowa `tax/dividends.py::payouts()`** — jedyna definicja grupowania po `pay_date`,
  obok istniejącej `is_estimated()` (ta sama zasada: jedna definicja, nie kilka
  rozjeżdżających się z czasem). `per_share_history()`, `reconcile_schedule()` i teraz
  `_section_g()` czytają stąd zamiast każde na nowo wyprowadzać ten sam fakt.
- **`dividend_outlook.py::reconcile_schedule()`** — jedno zapytanie zamiast dwóch rund
  (`JOIN` zamiast ręcznie budowanego `IN (?,?,...)`), jedna ścieżka dopasowania zamiast
  osobnej dla trafienia dokładnego i okna ±5 dni.
- **`dividend_outlook.py::calendar()`** — fallback kadencji przy zdegenerowanym
  `gap_days` teraz zapisuje się do `assumptions` i loguje ostrzeżenie, zamiast cicho
  naprawiać się przy jednoczesnym pokazywaniu userowi błędnego `median_gap_days=0`
  (honesty contract modułu).
- **`importers/computershare_pdf.py::find_unmatched_dividend_lines()`** — tani regex
  kształtu sprawdzany przed drogim `_DIVIDEND_RE` (kolejność testów), klucz konfliktu
  `dividend_unparsed` zbudowany z dwóch dat zamiast hasha całej linii (hash łamał
  idempotencję przy zmianie samego paddingu kolumn między importami — pdfplumber nie
  gwarantuje identycznych szerokości).

### Zweryfikowano
1077 testów zielonych (1065 + 12 nowych: kontrakt `payouts()`, regresja liczby dywidend
w sekcji G, dedupe konfliktu mimo różnego paddingu kolumn). Cleanupy w
`per_share_history()`/`reconcile_schedule()`/detektorze nie zmieniły ani jednej istniejącej
asercji — behavior-neutral, potwierdzone przebiegiem pełnego zestawu testów przed i po.

## [0.17.2] - 2026-08-20

Naprawa skutków ubocznych 0.17.1 (`/code-review`, tego samego dnia po
odzyskaniu dywidendy LTI). Fix 0.17.1 był poprawny, ale odsłonił niepisany
niezmiennik: `dividends.pay_date` przestał być unikalny — Computershare drukuje
osobny wiersz „Dividend (Reinvested)" na każdy koszyk planu (LTI, ESPP) tej
samej wypłaty, bez identyfikatora planu w kolumnach. Trzy konsumenty zakładały
jeden wiersz na datę.

**Widoczna zmiana:** prognoza NTM na `/dividends` (i w encji HA
`sensor.nokia_dividend_outlook_ntm_gross_eur`, i w dziennym pushu co-pilota)
**spadnie** z ~509 EUR na ~446 EUR. To korekta, nie regresja — zdublowany
wiersz wypychał najstarszą z 4 realnych wypłat z okna liczącego medianę
stawki, zawyżając ją o ~14%.

### Naprawiono
- **`dividend_outlook.py::per_share_history()` — grupowanie po `pay_date`
  przed liczeniem mediany/kadencji/okna.** Bez tego druga wypłata na tej samej
  dacie wstrzykiwała odstęp 0 dni do mediany kadencji (91 → 88 dni na danych
  produkcyjnych) i wypychała najstarszą wypłatę z okna `lookback=4` (3 różne
  wypłaty zamiast 4, `per_share_eur` zawyżone ~14%). Stawka grupy liczona jako
  `sum(gross_eur)/sum(quantity)` (ważona, nie mediana per wiersz).
  `_MIN_REAL_PAYMENTS` porównywane teraz z liczbą RÓŻNYCH wypłat, nie wierszy —
  przywraca honesty contract z docstringu modułu.
- **`dividend_outlook.py::calendar()` — twardy fallback gdy `gap_days <= 0`.**
  Zabezpieczenie defensywne: gdyby mediana odstępów kiedyś jednak spadła do 0
  (grupowanie wyżej temu zapobiega, ale to jedyna bariera), pętla projekcji
  zdarzeń szacowanych (`while True: cur_dt += timedelta(days=gap_days)`)
  nigdy by się nie skończyła. Fallback: kadencja z `payments_per_year`.
- **`dividend_outlook.py::reconcile_schedule()` — dopasowanie na poziomie
  DATY, nie pojedynczego wiersza `dividends`.** Rata ogłoszona na wypłatę z
  dwoma wierszami-koszykami dawała `len(exact) == 2`, łamiąc regułę
  „dokładnie jeden kandydat" — rata nigdy się nie dopasowywała, na zawsze
  pokazana jako niezrealizowana na `/dividends`. `matched_dividend_id`
  wskazuje teraz na wiersz o najniższym `id` w grupie jako reprezentanta całej
  daty; raz dopasowana data jest wyłączona z puli kandydatów w całości.
- **`importers/computershare_pdf.py` — nowy detektor
  `find_unmatched_dividend_lines()`.** 0.17.1 naprawiło JEDEN wariant kolumnowy
  (Entitled Quantity bez kropki); `parse_dividends()` dalej pomija każdą inną
  niedopasowaną linię gołym `continue`, bez logu — jedyną siatką bezpieczeństwa
  była kontrola salda z tolerancją 2,0 akcji (zadziałała tylko bo luka 0.17.1
  wynosiła 7,82 akcji; ułamkowa luka ESPP zmieściłaby się pod tolerancją i
  przepadłaby bez śladu z sekcji G PIT-38). Nowy import_statement() flaguje
  teraz KAŻDĄ linię w kształcie wiersza dywidendy (dwie kolumny dat + ≥5 „EUR"),
  która nie dopasowała żadnego wzorca, jako konflikt `dividend_unparsed` +
  log ostrzeżenia — cała rodzina przyszłych wariantów formatu, nie tylko ten
  jeden.

### Zweryfikowano
Na read-only snapshocie bazy produkcyjnej (post-0.17.1, z odzyskanym wierszem
LTI): `per_share_history()` wraca do `median_gap_days=91`, 4 różne daty w
oknie, `per_share_eur≈0,034971` — dokładnie wartości sprzed 0.17.1, mimo że
baza zawiera teraz odzyskaną dywidendę LTI (109,36 EUR, 2734 akcji). Ponowny
import realnego wyciągu z 2026-08-19 na świeżej bazie: 4 wiersze dywidend, zero
konfliktów `dividend_unparsed`. 1065 testów zielonych (1049 + 16 nowych),
zero fałszywych alarmów detektora na wszystkich 6 dostępnych realnych
wyciągach Computershare.

## [0.17.1] - 2026-08-19

Bugfix produkcyjny — dywidenda reinwestowana od transzy LTI (RS Award) po cichu
znikała z importu, dając rosnący co kwartał konflikt salda (`balance`) na `/imports`.

### Naprawiono
- **`importers/computershare_pdf.py` — `_DIVIDEND_RE` gubił wiersz „Dividend
  (Reinvested)" dla planów LTI.** Pole „Entitled Quantity" wymagało kropki
  dziesiętnej (`_NUM`), a Computershare drukuje je dla LTI jako całą liczbę akcji
  bez kropki (np. `2734`), w przeciwieństwie do ułamkowych ilości ESPP (np.
  `154.663115`). Cały wiersz nie dopasowywał się do regexu i dywidenda znikała
  bez śladu — nie trafiała ani do `dividends`, ani jako lot `dividend_drip`, i
  bez logu błędu. Naprawa: pole „Entitled Quantity" używa teraz `_INT` (kropka
  opcjonalna), tak jak już istniejące pola „Quantity" w Withhold-to-Cover Typ A.
  Znalezione na produkcji przy imporcie wyciągu z 2026-08-19: brakowało dywidendy
  z record date 2026-07-24 od 2734 akcji LTI (vesting 2026-07-05/06), brutto
  109,36 EUR, reinwestowane 7,81916 akcji po 9,091 EUR — co dawało konflikt
  salda `balance:2026-08-18` (luka 9,43 akcji, tolerancja 2,0).
- Nowy regresyjny test jednostkowy na dokładnie tym wierszu z realnego wyciągu
  (`tests/test_computershare_pdf.py`); pełny zestaw 1049 testów zielony.

## [0.17.0] - 2026-08-16

Krok 33 (`docs/PLAN_KROK_33_copilot.md`), czwarta fala z Roadmapy v2 — asystent
proaktywny (co-pilot). Zero migracji, zero nowej integracji AI, zero nowych
sensorów MQTT, zero zmian w `templates/settings.html` (trzy nowe ustawienia
zostają options-only, jak `risk_free_rate_pct` z 0.16.0).

### Dodano
- **Nowy `ai/copilot.py`** — jeden dzienny job (07:15) spina trzy już policzone
  warunki (zbliżający się vesting w oknie 30 dni, niewykorzystana strata z lat
  ubiegłych + zysk w bieżącym roku, zbliżająca się dywidenda w oknie 30 dni) w
  JEDNĄ złączoną wiadomość push przez `notify.family`, narrowaną przez AI #2 z
  łańcucha czatu (0.13.0) — ten sam kontrakt „liczby liczy silnik, AI tylko
  narruje". W odróżnieniu od czatu wiadomość ZAWSZE zawiera deterministyczne
  zdania silnika (nie tylko narrację) — push to sam tekst, bez renderowanej
  obok tabelki, więc halucynacja liczby nie byłaby widocznie sprzeczna z
  niczym.
- **Anti-spam per warunek** przez `alerts_log` (30-dniowy cooldown,
  `copilot_min_interval_days`) — `alerts.py::allow_fire`/`log_fired`
  upublicznione właśnie dla tego reużycia (były `_allow_fire`/`_fire`).
- **Nowy `GET /api/preview/copilot`** — podgląd bez skutków ubocznych (bez AI,
  bez wysyłki, bez konsumpcji cooldownu), do bezpiecznej weryfikacji na
  produkcji, `?today=` opcjonalny.
- Trzy nowe ustawienia: `copilot_enabled` (domyślnie włączone, ale nieaktywne
  bez `notify_service`), `copilot_time` (domyślnie 07:15),
  `copilot_min_interval_days` (domyślnie 30, `0` wyłącza anti-spam).

### Zmieniono
- `alerts.py`: `_allow_fire`→`allow_fire`, wyodrębniony `log_fired` z `_fire`
  (zachowanie bez zmian, cała istniejąca suita `test_alerts.py` bez modyfikacji
  poza dwoma nowymi testami pinującymi publiczne API).

### Decyzje projektowe
- Vesting w co-pilocie NIE używa `vest_reminder_days` (już konsumowane przez
  istniejący `check_vest_reminders` o 06:30 — użycie tego samego progu dałoby
  dwa powiadomienia o tej samej transzy tego samego ranka) ani
  `due_for_reminder()`/`mark_reminder_sent()` (też już konsumowane przez ten
  sam job) — własna stała `_LOOKAHEAD_DAYS=30` + `unvested_summary()`
  (read-only).
- Zdania dla warunków vesting/strata reużywają KODU
  `dashboard_insights.today_worth_knowing()` (z resztą sygnałów wyzerowaną),
  nie kopiują tekstu — dashboard i push nigdy się nie rozjadą.
- Telegram (wspomniany w roadmapie jako opcjonalny kanał) odłożony — most
  wciąż w budowie, tylko `notify.family` w tej fali.

### Zweryfikowano
- TDD: `tests/test_ai_copilot.py` (39 testów) + rozszerzenia
  `test_prompts.py`/`test_alerts.py`/`test_web.py`, wszystkie napisane i
  zaobserwowane w stanie RED przed implementacją.
- 1048 testów (1001 → 1048, +47), bez regresji.
- Sprawdzenie na realnych danych produkcyjnych przez `GET /api/preview/copilot`
  (zero realnego push podczas weryfikacji).

## [0.16.1] - 2026-08-16

Patch tego samego dnia — bug znaleziony przy weryfikacji 0.16.0 na produkcji.

### Naprawiono
- **Zmienność/Sharpe/drawdown liczone naiwnie z `market_value_eur`** myliły realny ruch
  ceny ze zmianą ilości akcji (vesting LTI, dopasowanie ESPP, sprzedaże) — dzień
  dużego vestingu wyglądał jak +1000% "zwrotu". Produkcja pokazała zmienność
  annualizowaną +1015,8%, matematycznie niemożliwe dla realnej akcji. `analytics/risk.py`
  przyjmuje teraz opcjonalny `cashflows` (ten sam kształt co
  `returns.py::build_twr_cashflows()`), netujący kontrybucje/wypłaty przed policzeniem
  dziennego zwrotu — dokładnie ten sam mechanizm, którego `twr()` już używał.
  `max_drawdown()` liczy teraz peak-to-trough na chainowanym indeksie zwrotów netto,
  nie na surowych wartościach, żeby duża sprzedaż nie wyglądała jak fałszywy drawdown.

### Zweryfikowano
- TDD: 5 nowych testów demonstrujących bug (failing przed poprawką), 10 oryginalnych
  bez zmian (zero `cashflows` = zero adjustycji, identyczne zachowanie jak 0.16.0).
- 1001 testów (996 → 1001), bez regresji.

## [0.16.0] - 2026-08-16

Krok 32 (`docs/PLAN_KROK_32_ryzyko.md`), trzecia fala z Roadmapy v2 — metryki ryzyka
portfela na `/wyniki`. Zero migracji, jedno nowe ustawienie (`risk_free_rate_pct`),
zero nowych sensorów MQTT.

### Dodano
- **Nowy `analytics/risk.py`** — `sharpe_ratio()`, `max_drawdown()`,
  `volatility_annualized()`, czysty Python (bez numpy — ta sama zasada co
  `analytics/returns.py` z 0.9.0, powód: musl/armv7). Wejście: seria
  `market_value_eur` z już zmaterializowanej `portfolio_history`. Annualizacja
  stałą `sqrt(252)` (dni sesyjne) — spójna z tym, że tabela jest budowana
  wyłącznie z dni notowania, nie osobne założenie.
- **Nowa karta „Ryzyko portfela”** na `/wyniki`: Sharpe ratio, zmienność
  annualizowana, maksymalny spadek (drawdown), z zastrzeżeniem, że metryki dla
  pojedynczej spółki pracowniczej są z natury gorsze (brak dywersyfikacji) niż
  dla zdywersyfikowanego portfela.
- Nowe ustawienie `risk_free_rate_pct` (statyczna wartość, domyślnie `3.0`, nie
  live-fetch — jawna decyzja z `ROADMAP.md`).

### Zweryfikowano
- TDD: `tests/test_analytics_risk.py` napisane przed `analytics/risk.py`,
  obserwowane w stanie RED (ImportError) przed implementacją.
- 996 testów (986 → 996, +10 `test_analytics_risk.py`), bez regresji.

## [0.15.0] - 2026-08-16

Krok 31 (`docs/PLAN_KROK_31_koncentracja_v2.md`), druga fala z Roadmapy v2 — ryzyko
koncentracji v2: benchmark branżowy i planer systematycznego wyjścia. Zero migracji,
zero nowych ustawień (`other_net_worth_pln`/`concentration_alert_pct` już istniały od
kroku 26), zero nowych sensorów MQTT.

### Dodano
- **Benchmark branżowy 10–15%** na karcie „Ryzyko koncentracji" (`/plan`) — punkt
  odniesienia (BofA Private Bank) pokazany jako nakładka na pasku, OBOK progu
  użytkownika (`concentration_alert_pct`), nie zamiast niego. `advisor.concentration()`
  zwraca teraz też `benchmark_low_pct`/`benchmark_high_pct` (stałe modułowe).
- **Planer systematycznego wyjścia** — nowa `advisor.exit_plan()`: „sprzedawaj N akcji
  miesięcznie/kwartalnie przez K okresów", symulacja FIFO na lokalnej kopii lotów (zero
  zapisu do bazy, jak `espp_plan`/`optimize_sale_timing`), z podatkiem rok-po-roku
  (netowanym realną stratą z lat ubiegłych, bez interakcji między latami samego planu —
  udokumentowany kompromis), przepadkiem dopłaty ESPP per okres (dopasowanie przestaje
  być zagrożone po znanej z góry dacie uwolnienia transzy, nawet jeśli `vests.status` w
  bazie jeszcze się nie zaktualizował) i porównaniem koncentracji przed/po planie.
  Piąta karta na `/plan`, nowy `GET /api/preview/exit-plan`.
- Daty okresów planu liczone przez `dateutil.relativedelta` (już przypięty w
  `requirements.txt`, dotąd nieużywany) — precyzyjne przycinanie końca miesiąca.

### Zweryfikowano
- 986 testów (964 → 986, +22: 14 `test_advisor.py`, 8 `test_web.py`).
- Cała suita bez regresji po dodaniu dwóch kluczy do `concentration()`.

## [0.14.0] - 2026-08-16

Krok 30 (`docs/PLAN_KROK_30_dywidendy.md`), pierwsza fala z Roadmapy v2
(`docs/ROADMAP.md`) — kalendarz i prognoza dywidend.

Rozpoznanie na realnych danych produkcyjnych przy planowaniu obaliło dwie przesłanki
pierwotnego zapisu w roadmapie: Nokia płaci **kwartalnie**, nie raz w roku (realne
record date 2023-2026 potwierdzają rytm), i harmonogram ogłoszeń dostał **nową tabelę**
zamiast pól w ustawieniach (decyzja użytkownika — WZA uchwala kwotę roczną w 4 ratach,
chce wpisać cały harmonogram naraz). Oba odstępstwa udokumentowane wprost w
`docs/ROADMAP.md`.

### Dodano
- **Migracja v10: `dividend_schedule`** — ogłoszony harmonogram WZA. Klucz naturalny
  `(fiscal_year, instalment)`, trzy poziomy pewności (`dates_confirmed` odróżnia
  potwierdzoną datę od samej zapowiedzianej kwoty), `matched_dividend_id` łączy ratę
  z realną wypłatą po jej zaimportowaniu.
- **Nowy moduł `dividend_outlook.py`** (nie `tax/dividends.py::forecast()` — kolizja
  nazwy z prognozami CENOWYMI, `forecasts.py`/`forecast_1w_eur`/...). `per_share_history()`
  liczy stawkę na akcję jako medianę ostatnich 4 REALNYCH wypłat, wykluczając wiersze
  odtworzone z „Vested Dividend Shares” (`taxdiv.is_estimated()`, nowa funkcja dzielona
  z `tax/pit38.py`) — te mają w polu ilości akcje kupione z reinwestycji, nie bazę
  uprawnioną, więc naiwne liczenie dałoby stawkę ~150× za wysoką. Poniżej 4 realnych
  wypłat silnik nie zgaduje — zero zdarzeń szacowanych, tylko jawny powód.
- `entitled_base()`/`qty_on()` — dywidenda liczona od akcji FAKTYCZNIE posiadanych
  (wolne + z ograniczeniem zbycia), nie od zablokowanych transz ESPP/LTI. `calendar()`
  scala raty z harmonogramu z zdarzeniami szacowanymi (rata ogłoszona zawsze wypiera
  szacowaną w tym samym kwartale), podatek liczy ISTNIEJĄCYM łańcuchem sekcji G
  (`compute_dividend_tax`/`compute_dividend_tax_pln`), zero nowej matematyki podatkowej.
- **`/dividends`**: karta „Kalendarz” (wykres + tabela zdarzeń, badge
  potwierdzona/zapowiedziana/szacowana, horyzont `?lata=1|3|5`), karta „Ogłoszony
  harmonogram” (formularz na 4 raty naraz, bez walidacji dat przyszłych — to sens tej
  tabeli), karta „Założenia prognozy” (stawka z pasmem niepewności, liczba wypłat
  rocznie, ile realnych/szacunkowych wypłat wzięto pod uwagę).
- 3 nowe sensory MQTT: `next_dividend_date` (+ atrybuty), `dividend_next_12m_gross_eur`,
  `dividend_next_12m_net_pln` — nazwy świadomie omijają `forecast_*`.

### Zweryfikowano
- Na realnych danych produkcyjnych: stan posiadania skoczył ~24× (119,66 → 2 888,66
  akcji) przez vesting ESPP/LTI między ostatnią realną wypłatą a dziś — dokładnie
  sytuacja, po którą ta fala powstała. `dividends.quantity`/`gross_eur` mają dwie różne
  semantyki zależnie od pochodzenia wiersza, potwierdzone przez bezpośrednie
  sparsowanie 5 realnych wyciągów Computershare przed implementacją.

60 nowych testów (904 → 964), TDD przez cały krok.

## [0.13.1] - 2026-08-16

Naprawa realnego błędu znalezionego na żywo, tego samego dnia co 0.13.0 — pierwsze prawdziwe
pytanie zadane przez `/asystent` na produkcji nie rozpoznało intencji, mimo poprawnego klucza i
działającego routera.

### Naprawiono
- **`CHAT_INTENT_SCHEMA` łamał się na Gemini structured output** — `params.*` używały wzorca
  `"type": [X, "null"]` (nullable union) do wyrażenia opcjonalnych parametrów. Gemini (zarówno
  bezpośrednio przez `ai/gemini.py`, jak i przez router freellmapi routing na Google) zwracał
  HTTP 400 `"Proto field is not repeating, cannot start list"` DOKŁADNIE na tej ścieżce —
  `response_schema` Gemini nie wspiera typu jako listy. Skutek na produkcji: `local` i `gemini`
  padały jednakowo (ten sam schemat, ten sam backend), `anthropic` (trzecie ogniwo) też odpadał —
  ale z zupełnie innego, niezwiązanego powodu (wyczerpane środki na koncie, nie błąd kodu) —
  więc każde pytanie kończyło się jako `intent="inne"`.
- Żaden inny schemat w `ai/prompts.py` nigdy nie używał nullable-union — wzorzec był unikalny dla
  tego jednego schematu, wprowadzony w 0.13.0 bez sprawdzenia na żywym Gemini przed wydaniem.
  Naprawione powrotem do sprawdzonego wzorca: pojedynczy typ + pominięcie z `required` (jak
  opcjonalne pole w `SCORE_NEWS_SCHEMA`) — model po prostu pomija parametr, którego pytanie nie
  zawiera, zamiast wpisywać `null`.

904 testy (bez zmiany liczby — poprawka schematu, nie nowej funkcji).

## [0.13.0] - 2026-08-16

Krok 29 (`docs/PLAN_KROK_29_asystent.md`), szósta fala z `docs/ROADMAP.md` — Asystent: czat nad
własnymi danymi. Ostatnia fala funkcjonalna z pierwotnej roadmapy; 1.0.0 zostaje zarezerwowane
(zgodnie z pierwotną decyzją) na wydanie po jednym pełnym sezonie rozliczeniowym na tym silniku.

### Dodano
- **Strona `/asystent`** + pole szybkiego pytania na pulpicie — pytanie w naturalnym języku
  polskim, trójstopniowo: AI #1 rozpoznaje intencję (jeden z 11 tematów, `CHAT_INTENT_SCHEMA`),
  Python liczy odpowiedź ISTNIEJĄCYM, już przetestowanym silnikiem (zero nowej matematyki), AI #2
  (opcjonalna, `ai_chat_narration_enabled`) ubiera policzone liczby w zdanie po polsku. Liczby
  renderuje szablon z wyniku silnika, nigdy tekst modelu — halucynacja kwoty strukturalnie
  niemożliwa. Wymuszone przez `ai/provider.py::analyze()`, który obsługuje tylko ustrukturyzowany
  JSON, bez pętli tool-calling.
- **11 intencji**, każda deleguje do jednej istniejącej funkcji: podatek ze sprzedaży
  (`tax/whatif.py::simulate_sale`), ile mogę sprzedać (`tax/lots.py`/`tax/grants.py`), vesting
  (`tax/grants.py::vesting_timeline`), ile zarobiłem (`portfolio.py`/`tax/policy.py`), dywidendy
  w roku i PIT za rok (`tax/pit38.py::annual_report`), koszt sprzedaży teraz i kiedy sprzedać
  (`advisor.py`), porównanie z benchmarkiem (`sensors.py::results_values`), straty z lat
  ubiegłych (`tax/losses.py`), koncentracja majątku (`advisor.py::overview`). Walidacja paramów
  przed silnikiem, uczciwa porażka na `InsufficientLotsError`/`CostBasisMissingError` zamiast
  zmyślonej liczby, nieznana intencja z modelu → „inne”, nigdy wyjątek do użytkownika.
- **Karta „Stan AI”** na `/ustawienia` + pasek nad `/asystent` (`ai/status.py`) — domknięcie długu
  z roadmapy 0.8.1: circuit breaker i liczniki wywołań istniały od kroku 6/7, ale nie miały
  żadnego konsumenta w UI. Per ogniwo: wywołania/tokeny dziś, limit i ile zostało, stan obwodu,
  ostatni błąd; plus osiągalność lokalnego routera freellmapi.
- 3 nowe ustawienia: `ai_chat_enabled`, `ai_chat_narration_enabled`, `ai_max_calls_per_day_local`.
- Migracja bazy v9: `chat_log` (log pytań/intencji/odpowiedzi, przycinany do ostatnich 200).

### Naprawiono
- **Dzienny limit AI był globalny, nie per ogniwo** — `ai/provider.py::analyze()` sprawdzał
  wspólną pulę RAZ, przed całą pętlą łańcucha, więc wyczerpanie limitu płatnego `gemini`/
  `anthropic` blokowało też darmowy lokalny router `freellmapi`, mimo osobnego klucza i osobnych
  pieniędzy. Teraz limit sprawdzany per ogniwo, w pętli — wyczerpanie jednego pozwala przejść do
  następnego.

### Bez zmian (celowo)
- Zero nowych sensorów MQTT i zero zmian w `tax/*.py` — czat i status AI są warstwą UI nad
  istniejącymi silnikami i licznikami.
- Statystyki panelu admina routera freellmapi (`/api/health`, `/api/analytics/summary`) —
  zmierzone empirycznie: wymagają osobnej sesji e-mail+hasło, klucz Bearer używany przez
  `/v1/chat/completions` ich nie otwiera. Kod mimo to próbuje tym kluczem i degraduje czysto do
  braku danych, bez dokładania kolejnego sekretu do opcji dodatku.

904 testy (831→904, TDD przez wszystkie 8 podkroków).

## [0.12.0] - 2026-08-16

Krok 28 (`docs/PLAN_KROK_28_ux_mobile.md`), piąta fala z `docs/ROADMAP.md` — UX/mobile
+ wykresy. Retrofit wszystkich istniejących stron pod mobile-first + trzy nowe wizualizacje
Chart.js, w sześciu podkrokach (28.1–28.6), każdy osobno zweryfikowany testami i Playwright.

### Dodano
- **Globalny przełącznik waluty PLN/EUR** w nagłówku (zapamiętany w `localStorage`) — nowy
  `cur_block()` w `_macros.html` renderuje obie waluty naraz, CSS przełącza widoczny wariant;
  wykresy (`/wyniki`) przerysowują się bez przeładowania strony (`nt:currency-change`).
- **Tabele → karty poniżej 430px** — `<table>` zostaje w DOM (CSS-only), etykiety z `data-label`
  przez `::before`; zastosowane na Lotach, Sprzedażach, Grantach, Dywidendach, Newsach.
- **Globalny selektor roku podatkowego** w nagłówku — zastąpił trzy zdublowane kopie na
  `/pit38`, `/sales`, kreatorze (`@app.context_processor`).
- **Trzy nowe wykresy**: donut trzech kubełków portfela (pulpit), słupki dywidend rok po roku,
  waterfall Poz. C na `/pit38` (przychód→koszt→dochód→strata odliczona [informacyjnie]→
  podatek→na rękę — suma zgodna z silnikiem co do grosza).
- **„Dziś warto wiedzieć"** na pulpicie — 0-3 zdania deterministyczne (bez AI): zmiana kursu,
  najbliższy vesting, sygnał podatkowy (tylko gdy jest i dostępna strata, i zysk w tym roku).
- Sortowanie kolumn (Loty, Dywidendy, Newsy), „Pokaż więcej" na Newsach (limit 50→200), sticky
  pasek z ceną/wartością portfela na pulpicie, jednolite stany puste (`empty_state()`), szkielety
  ładowania wykresów, widok do druku na `/wyniki` i `/plan`.

### Naprawiono
- **Kontrfaktyczny benchmark OMXH25** (`/wyniki` i sensor MQTT
  `benchmark_omxh25_counterfactual_pln`) liczył się w EUR (przepływy z `build_xirr_cashflows`
  są EUR, OMXH25 zarejestrowany jako `currency="EUR"`) i publikował się bez konwersji pod
  jednostką/nazwą „PLN" od kroku 25 (0.9.0) — realna wartość EUR podpisana jako PLN, zawyżenie/
  zaniżenie o rząd kursu EUR/PLN (~4x). Znalezione empirycznie przy budowie przełącznika waluty.

### Bez zmian (celowo poza falą)
- Oś czasu vestingu z pierwotnego planu — okazała się już istnieć (`.tl-rail`/`.tl-dot` z kroku 26).
- Filtrowanie rocznego na `/wyniki`/`/grants`/`/dividends`/`/lots` — pierwotny szkic planu to
  zakładał, ale roadmapa mówiła tylko o konsolidacji trzech ISTNIEJĄCYCH selektorów w jeden.

831 testów (od 820 na starcie fali, +11 nowych dla `dashboard_insights.py`, TDD).

## [0.11.0] - 2026-08-16

Krok 27 (`docs/PLAN_KROK_27_straty_kreator.md`), czwarta fala z `docs/ROADMAP.md` — Podatki:
straty z lat ubiegłych i kreator rozliczenia rocznego. Dwie realne luki: silnik podatkowy znał
dochód ujemny (`income_pln < 0`), ale strata po prostu znikała (`tax_pln = max(0, ...)` zerował
podatek bez zapisania faktu, że strata w ogóle wystąpiła) — art. 9 ust. 3-3a ustawy o PIT pozwala
odliczyć ją w kolejnych 5 latach; i rozliczenie roczne nie miało żadnego śladu „co już sprawdziłem"
poza pamięcią użytkownika.

### Dodano
- **Straty z lat ubiegłych** (`tax/losses.py`) — silnik liczy straty per rok per polityka kosztu
  (trzy niezależne salda — `own_only`/`own_plus_drip`/`all_at_acquisition` dają trzy różne historie
  strat), pilnuje 5-letniego okna odliczeń i limitu z art. 9 ust. 3-3a (całość jednorazowo dla strat
  do 5 mln zł, 50%/rok gdy odliczenie już rozłożone na raty). Nigdy nie nadpisuje bezwarunkowo
  wiersza straty, który ma już zarejestrowane odliczenia — korekta danych zmniejszająca stratę
  poniżej już wykorzystanej kwoty zgłasza konflikt do ręcznej decyzji, nie ciszej nadpisuje.
- **`/pit38/kreator`** — checklista rozliczenia rocznego, samosprawdzająca się z bazy (import
  wyciągu, rozstrzygnięte konflikty, saldo zgodne z wyciągiem — blokują zamknięcie roku; sekcja G
  bez szacunków, decyzja o odliczeniu straty — informacyjne), formularz zapisu odliczenia straty per
  pozycja, zamknięcie/odblokowanie roku (migawka kwoty do zapłaty, nie zamrożenie samych danych —
  dopisanie brakującej transakcji po zamknięciu wciąż możliwe, tylko widocznie oznaczone jako
  rozjazd ze snapshotem).
- **Karta „Straty z lat ubiegłych"** na `/pit38` — dostępna strata, odliczone w tym roku, podatek po
  odliczeniu, link do kreatora. `total_due_pln` liczy się teraz WYŁĄCZNIE z jawnie zarejestrowanych
  odliczeń (kreator), nigdy z automatycznego maksimum — strata dostępna to nie strata użyta.
- **Optymalizator momentu sprzedaży** na `/plan` — „sprzedaż dziś vs 2 stycznia następnego roku":
  różnica podatku (z uwzględnieniem dostępnej straty), różnica przepadku dopasowania ESPP,
  rekomendacja kierunku decyzji liczona deterministycznie (nie przez AI).
- 2 nowe sensory MQTT: `loss_available_pln`, `loss_used_this_year_pln`.
- Migracja bazy v8: `tax_loss_carryforward`, `tax_loss_deductions`, `tax_year_closed`.

### Bez zmian
- Podstawa prawna (art. 9 ust. 3-3a ustawy o PIT) opisana w kodzie jako stan wiedzy z planowania,
  nie cytat z Dziennika Ustaw — do potwierdzenia na aktualnym tekście ustawy przed pierwszym realnym
  użyciem (żaden z lat 2023-2026 w danych produkcyjnych nie jest dziś stratny w żadnej z trzech
  polityk, więc funkcja nie miała jeszcze okazji zadziałać na realnych pieniądzach).

820 testów (od 793 na starcie fali).

## [0.10.0] - 2026-08-15

Krok 26 (`docs/PLAN_KROK_26_doradca.md`), trzecia fala z `docs/ROADMAP.md` — Doradca planu
pracowniczego: jedyna część roadmapy, której nie da się kupić w narzędziu premium, bo żadne z nich
nie zna specyfiki polskiego ESPP/LTI. Cztery pytania, na które dodatek dotąd nie odpowiadał wprost:
ile tracę sprzedając dziś, kiedy co wpada, ile da mi regularna wpłata, czy nie mam za dużo w jednym
koszyku, który jest jednocześnie moim pracodawcą.

### Dodano
- **Strona „Plan"** (grupa „Portfel") — cztery karty:
  - **„Ile tracę, sprzedając dziś"** — dopisuje KWOTĘ do ostrzeżenia, które dotąd (od kroku 21)
    było samym zdaniem bez liczby. Przepadek dopasowania ESPP liczony proporcjonalnie do
    sprzedanych sztuk (mianownik = oryginalna ilość lotu), z tabelą per lot i (gdy pokrycie
    pozwala) nogą podatkową sprzedaży całego ograniczonego pakietu.
  - **„Harmonogram vestingu"** — oś czasu oczekujących transz (kafelki: w tym kwartale / w tym
    roku / w przyszłym roku, zaległe pokazywane osobno, nigdy zsumowane po cichu), pozioma szyna
    z kropkami na desktopie, pionowa lista na telefonie.
  - **„Planer ESPP"** — wpłata EUR/mc × liczba miesięcy × cena → akcje własne, akcje dopasowania,
    wartość na koniec, podatek wg aktywnej polityki kosztu; podgląd na żywo pod formularzem, trzy
    chipy scenariusza cenowego (bieżąca / −20% / +20%) zamiast suwaka, którym nie da się trafić na
    telefonie.
  - **„Ryzyko koncentracji"** — udział akcji pracodawcy (wartość rynkowa + oczekujące dopasowania)
    w łącznym majątku vs konfigurowalny próg ostrzeżenia; puste, dopóki „Reszta majątku" na
    Ustawieniach jest zerem (żeby nikomu, kto nic nie wpisał, nie wyskoczyło fałszywe 100%).
- 3 nowe sensory MQTT: `forfeit_value_pln`, `concentration_pct`, `vest_this_year_qty`.
- 2 nowe opcje/ustawienia: `other_net_worth_pln` (reszta majątku w PLN, zwykłe pole liczbowe —
  świadomie NIE encja HA), `concentration_alert_pct` (próg ostrzeżenia, domyślnie 25%).
- `tax/grants.py::restricted_own_lots()` (surowe fakty per ograniczony lot — ile dopasowania ESPP
  na nim wisi, `restricted_own_summary()` przepisane na delegację do niej, wyjście bit-w-bit
  identyczne) i `vesting_timeline()` (oś czasu, funkcja siostrzana do `unvested_summary()`, nie jej
  rozszerzenie — żeby nie ruszać kontraktu z trzema produkcyjnymi konsumentami).
- Nowy moduł `advisor.py` — `forfeit_summary()`/`forfeit_for_quantity()`/`forfeit_for_allocations()`
  (ta ostatnia przyjmuje kształt `simulate_sale()["lots_consumed"]` — hak dla przyszłego what-if na
  `/pit38`, bez nowej matematyki), `espp_plan()` (czysta, karmi syntetyczne loty do
  `tax/lots.py::_plan_fifo()` zamiast podrabiać dane w bazie), `concentration()`, `overview()`
  (jeden kompozytor dla strony `/plan` I sensora MQTT — nigdy dwóch różnych liczb dla tego samego
  faktu).
- `tax/whatif.py::_apply_policies()` — pętla trzech polityk kosztu wydzielona z `simulate_sale`
  bez zmiany zachowania, żeby planer ESPP liczył podatek DOKŁADNIE tą samą matematyką.
- **Brak migracji bazy** — świadomie: wszystkie cztery funkcje wyprowadzalne z istniejących danych
  (`lots`/`grants`/`vests` + jeden wiersz w tabeli KV `settings`).

### Zweryfikowano na realnych danych przed wdrożeniem
Trzy transze dopasowania ESPP (29,24 + 28,99 + 17,37 = 75,60606 szt.) implikują 151,20 akcji
własnych kupionych na tych datach, a ograniczonych jest tylko 142,7294 — różnica to ślad znanej
częściowej sprzedaży z 2025-10-27. Przewidziano ręcznie przed wdrożeniem: przepadek ≈ 71,37 szt.
(nie 75,60606 — gdyby reguła proporcjonalna nie zadziałała, obie liczby byłyby równe), wartość
≈ 587 EUR. Zgodność przewidywania z tym, co pokazała strona po deployu, to najostrzejszy sygnał, że
mianownik proporcji (`lots.quantity`, nie `qty_remaining`) i wykrycie częściowej sprzedaży działają
poprawnie.

## [0.9.0] - 2026-08-14

Krok 25 (`docs/PLAN_KROK_25_wyniki.md`), druga fala z `docs/ROADMAP.md` — wyniki: XIRR, TWR,
atrybucja zysku, kontrfaktyczny benchmark. Dotąd jedyną miarą zwrotu był punktowy
`unrealized_pnl_pct`/`total_return_pct` — zero miary zwrotu w czasie i zero rozbicia na to,
co go faktycznie napędza.

### Dodano
- **Strona „Wyniki"** (grupa „Portfel") — XIRR na wpłatach własnych (gotówka realnie
  wydana na akcje `own`; dopasowanie ESPP/LTI wchodzi tylko do wartości końcowej jako
  darmowy przypływ) obok TWR (neutralizuje moment wpłat, jedyna miara uczciwie
  porównywalna z indeksem), atrybucja zysku na pięć składników (zmiana kursu akcji /
  dopłata ESPP / akcje LTI / dywidendy gotówka+DRIP / efekt walutowy EUR-PLN —
  sumujące się co do grosza z zyskiem całkowitym, efekt walutowy liczony jako reszta
  z definicji), krzywa wartości portfela (PLN) na wykresie razem z kontrfaktycznym
  OMXH25 („gdyby te same wpłaty poszły w indeks"), tabela zwrotu rok po roku.
- 4 nowe sensory MQTT: `xirr_own_pct`, `twr_pct`, `fx_effect_pln`,
  `benchmark_omxh25_counterfactual_pln`.
- `analytics/` (nowy pakiet) — `history.py::rebuild()` (dzienna rekonstrukcja wartości
  portfela BEZ sieci, z lotów/alokacji sprzedaży/`quotes`/gęstych `nbp_rates`,
  materializowana w nowej tabeli `portfolio_history`), `returns.py::xirr()`/`twr()`
  (Newton + bisekcja awaryjna, czysty Python — bez numpy, `xirr()` zweryfikowany na
  referencyjnym przykładzie z dokumentacji Excela, 37.3%), `attribution.py::decompose()`,
  `benchmark.py::counterfactual()`/`counterfactual_series()`.
- `fx_nbp.backfill_range()` — gęsta seria kursów NBP (prerequisite krzywej wartości),
  kluczowana `effective_date` zamiast leniwego cache per zdarzenie podatkowe.
- Migracja bazy `v7` (`portfolio_history`).
- Dwa nowe joby schedulera: `backfill_nbp_range_job` (5:00, inkrementalny — pełny
  backfill 5 lat tylko przy pierwszym uruchomieniu) i `rebuild_portfolio_history_job`
  (5:30, po NBP).

### Naprawiono (znalezione w trakcie TDD, przed wdrożeniem)
- Krzywa wartości i tabela rok-po-roku na `/wyniki` były błędnie zagnieżdżone pod
  warunkiem „mam dzisiejszą cenę" w pierwszej wersji trasy, mimo że liczą się wyłącznie
  z `portfolio_history` (materializowanej nocnym jobem, niezależnej od bieżącego pollu
  cenowego) — strona pokazywałaby pusty wykres/tabelę przez cały dzień do najbliższego
  odświeżenia ceny, mimo że dane historyczne już były dostępne. Złapane testem przed
  wdrożeniem, nie na produkcji.

### Techniczne
- TDD przez cały krok — każdy moduł testowany na realnych obliczeniach, nie mockach.
  Kryterium akceptacji atrybucji: suma 5 składników == zysk całkowity z dokładnością do
  grosza, sprawdzane na scenariuszu mieszanym (own+matched+lti+DRIP+dywidenda gotówkowa,
  cena i FX oba w ruchu).
- `format.py`'s `money`/`qty`/`pct` (dotąd tylko karta „Portfel" na pulpicie) rozszerzone
  na `/wyniki` — druga strona pokazująca liczby zagregowane, nie wymagająca bajtowej
  zgodności z wyciągiem.
- 54 nowe testy (645 → 699), zero zmian w istniejących encjach/silniku podatkowym.

## [0.8.1] - 2026-08-14

Krok 24 (`docs/PLAN_KROK_24_backup.md`), pierwsza fala z nowej `docs/ROADMAP.md` — kopia
zapasowa i przywracanie danych. Dodatek nie miał dotąd żadnego sposobu na eksport własnych
danych ani ochronę przed znanym scenariuszem: cykl przeinstalowania add-onu (używany np. przy
odtwarzaniu ze starszego kodu, patrz `reference_supervisor_git_addon_rebuild`) czyści `/data`.

### Dodano
- **Strona „Kopia zapasowa"** (grupa „Dane") — eksport pełnego zrzutu bazy jako ZIP
  (`nokia.db` przez spójny `Connection.backup()`, `manifest.json` z wersją/schematem/licznikami
  wierszy, czytelne CSV sześciu tabel: loty/sprzedaże/alokacje/granty/transze/dywidendy).
- **Przywracanie z podglądem różnicy przed zapisem** — wgranie ZIP-a pokazuje ile wierszy
  przybędzie/zniknie/zostanie bez zmian per tabela, dopiero jawne potwierdzenie zapisuje.
  Ten sam kontrakt „nigdy nie nadpisuj w ciemno" co importer Computershare. Kopia z nowszego
  schematu niż obsługiwany przez zainstalowane wydanie jest odrzucana z czytelnym komunikatem
  (starszy schemat jest dozwolony — dociąga go `migrate()` po przywróceniu).
- **Nocny auto-snapshot** (4:00) do `/share/nokia_tracker/backup/nokia_YYYY-MM-DD.zip`,
  rotacja ostatnich 14 dni.
- `backup.py` — `export_zip()`/`restore_preview()`/`restore_apply()`, testowalne bez
  Flaska/schedulera na prawdziwych plikach SQLite. `db.SCHEMA_VERSION` (nowa stała, `PRAGMA
  user_version` docelowe po pełnym `migrate()`) jako jedno źródło prawdy zamiast duplikowania
  liczby migracji w kolejnych modułach.

### Techniczne
- TDD przez cały krok — 13 nowych testów (6 `backup.py` + 7 tras `/dane`), 645 total
  (632 → 645), wszystkie napisane i obserwowane jako czerwone przed implementacją.
- Zero zmian w istniejących encjach MQTT czy silniku podatkowym/portfelowym.

## [0.8.0] - 2026-08-12

Krok 23 (`docs/PLAN_KROK_23_portfel_kafelki.md`) — karta „Portfel” na pulpicie przebudowana
wizualnie na kafelki. Dotąd karta miała trzy sekcje o różnym wyglądzie („W posiadaniu” jako
siatka statystyk, „Zablokowane” osobno, „Razem” na samym dole — często poza ekranem), liczby
bez separatora tysięcy i ilości z 4-5 miejscami po przecinku.

### Zmieniono
- **Karta „Portfel” jako suma na górze + trzy równorzędne kubełki**: „Wartość całkowita”
  (hero na samej górze, zamiast na dole jako „Razem”) nad trzema kafelkami — „Wolne” (można
  sprzedać), „Z ograniczeniem” (widoczny tylko gdy dotyczy, jak dotąd), „Zablokowane”
  (nienabyte dopasowania ESPP/transze LTI) — każdy z tą samą strukturą (ilość, kwota PLN,
  kwota EUR, linia kontekstowa), plus pasek wyniku (koszt bazowy, niezrealizowany P&L,
  całkowity zwrot, dywidendy netto) pod spodem. Liczby te same co dotąd — zero zmian w
  silniku podatkowym/rynkowym, wyłącznie prezentacja.
- **PLN jako waluta główna w tej karcie** (EUR jako druga linia) — jedyne miejsce w apce
  odpowiadające wprost na „ile to jest warte”; reszta stron zostaje przy EUR-głównym.
- **Separator tysięcy i skrócone ilości**: `money()`/`qty()`/`pct()` (nowy `format.py`,
  zarejestrowane jako filtry Jinja) — „143 618 zł” zamiast „143618”, „2 887,05 akcji” zamiast
  „2887.05134”. Pełna precyzja (4 miejsca) zostaje tam, gdzie liczy się zgodność co do grosza
  z wyciągiem: ostrzeżenie o zaległych transzach, strony Loty/Granty/PIT-38 — bez zmian.

### Dodano
- `portfolio.py::dashboard_buckets()` — składa `position_values()`/`restricted_own_summary()`/
  `unvested_summary()` (już liczone w `web.py::dashboard`) w strukturę trzech kubełków + sumę,
  zastępując ręczną arytmetykę, która wcześniej siedziała inline w widoku.
- `format.py` — `money()`/`qty()`/`pct()`, formatowanie liczb po polsku (separator tysięcy
  U+00A0, przecinek dziesiętny), `None` → „—”, nigdy pythonowy napis „None”.

## [0.6.0] - 2026-08-11

Krok 21 (`docs/PLAN_KROK_21_portfel_calkowity.md`) — całkowite zestawienie portfela na
pulpicie. Dotąd karta „Portfel” pokazywała wyłącznie akcje uwolnione (sumę otwartych lotów),
niewidoczne były ani zablokowane dopasowania ESPP/transze LTI, ani to, że część posiadanych
akcji ma ograniczenie zbycia.

### Dodano
- **Karta „Portfel” na pulpicie w trzech blokach**: „W posiadaniu” (bez zmiany liczb — P&L
  i całkowity zwrot nadal liczone z całej posiadanej pozycji — plus nowa linia wolne/z
  ograniczeniem, gdy część świeżo kupionych akcji własnych czeka na własne dopasowanie ESPP:
  sprzedaż przed jego uwolnieniem oznacza utratę dopłaty 50%), „Zablokowane — jeszcze
  nienabyte” (ilość, wartość szacunkowa EUR/PLN, najbliższa data dostępności, ostrzeżenie
  o transzach z minioną datą dostępności — nie wliczonych w „Razem”), „Razem” (posiadane +
  nadchodzące).
- `tax/grants.py::unvested_summary()` — jedno źródło prawdy dla „ile jest jeszcze
  zablokowane”, dzieli transze `pending` na nadchodzące/zaległe wg daty dostępności.
- `tax/grants.py::restricted_own_summary()` — które z JUŻ POSIADANYCH akcji własnych mają
  ograniczenie zbycia. Reguła wyprowadzona z danych (lot `own` jest ograniczony dokładnie
  wtedy, gdy istnieje transza `pending` z tą samą datą alokacji co data nabycia lotu), nie
  sparsowana z sekcji wyciągu — sama się aktualizuje, gdy dopasowanie zvestuje.

### Naprawiono
- **Data „zaległości” transz ESPP liczona ~4 tygodnie za wcześnie.** Wyciąg Computershare ma
  trzy daty w harmonogramie (Allocation/Vesting/Available from) — akcje realnie wpływają na
  konto w dacie `Available from`, nie `Vesting Date`. Importer parsował `Available from` od
  kroku 13, ale nigdzie go nie zapisywał (kolumna nie istniała) — `list_espp`/
  `list_lti_grouped` liczyły `overdue` po samej dacie nabycia, więc każda sierpniowa transza
  ESPP wyglądała na zaległą, zanim Computershare w ogóle zdążył ją zaksięgować. Migracja `v5`
  (`vests.available_from`) + `backfill_available_from()` uzupełnia kolumnę też na transzach
  dodanych przed tym krokiem, przy ponownym imporcie istniejącego wyciągu.

### Zmiana zachowania (świadoma)
- `sensor.nokia_tracker_next_vest_date` pokazuje teraz datę DOSTĘPNOŚCI (`available_from`),
  nie datę nabycia (`vest_date`) — do wgrania świeżego wyciągu realnie zmieni wartość.
  `sensor.nokia_tracker_unvested_qty` bez zmiany semantyki.

### Techniczne
- `sensors.py::grants_values()` przepisane na delegację do `unvested_summary()` — jedna
  definicja „nienabytego” zamiast dwóch rozjeżdżających się implementacji.
- Migracja bazy `v5` (`ALTER TABLE vests ADD COLUMN available_from`).
- TDD; 602 testy total, wszystkie zielone.

## [0.5.3] - 2026-08-11

Znalezione zaraz po wdrożeniu 0.5.2, przy weryfikacji na żywo po ponownym imporcie
5 plików przez użytkownika: sekcja G 2022-2024 zadziałała poprawnie, ale stary,
nieaktualny konflikt salda w kolejce (`/imports`) nadal wisiał — mimo że świeże
przeliczenie po naprawie z 0.5.2 wykazało, że saldo się teraz zgadza.

### Naprawiono
- **Nieaktualne konflikty salda nie znikały same** — `reconcile_holdings()`
  zapobiegała tylko NOWYM fałszywym alarmom (0.5.2), ale nigdy nie rozwiązywała
  już istniejącego, nierozstrzygniętego konfliktu `balance` z wcześniejszego,
  błędnego przebiegu, nawet gdy kolejny import wykazał, że saldo się teraz zgadza.
  Teraz: gdy świeże przeliczenie mieści się w tolerancji, wszystkie dotychczas
  nierozstrzygnięte konflikty `balance` (z dowolnego wcześniejszego importu)
  zostają automatycznie oznaczone jako rozwiązane.

### Techniczne
- 1 nowy test, TDD.

## [0.5.2] - 2026-08-11

Krok 20 (`docs/PLAN_KROK_20_reported_override.md`) — dokończenie kroku 19 po ponownym
imporcie 5 wyciągów przez użytkownika: naprawiony fałszywy alarm salda, nowy mechanizm
zgłoszonej wartości sprzedaży, odtworzona sekcja G dywidend 2022-2024.

### Naprawiono
- **Fałszywy alarm salda w kolejce konfliktów** — `reconcile_holdings()` (krok 19)
  odejmowała ilość z nierozstrzygniętego konfliktu Withhold-to-Cover Typu B nawet
  gdy ta sprzedaż była już zaksięgowana wcześniej ręcznie (np. przez `/lots/sell`,
  zanim istniał przycisk „Zatwierdź jako sprzedaż") — podwójne odjęcie tej samej
  ilości. `import_statement()` teraz automatycznie oznacza taki konflikt jako
  rozwiązany, gdy wykryje pasującą, już istniejącą sprzedaż.

### Dodano
- **Zgłoszona wartość sprzedaży** (`sales.reported_revenue_pln`/`reported_cost_pln`,
  formularz na `/sales`) — dla sprzedaży, gdzie faktycznie zgłoszona/zapłacona kwota
  różni się od tego, co wyliczyłby silnik z realnych lotów (np. deklaracja już
  złożona wg błędnej sumy z ręcznego arkusza i świadomie NIE jest korygowana).
  Nadpisuje TYLKO agregaty PIT-38 — realny ślad FIFO (`sale_allocations`/`lots`)
  zostaje niezmieniony i nadal widoczny, z wyraźną adnotacją różnicy między
  wyliczeniem silnika a wartością zgłoszoną.
- **Sekcja G dla lat 2022-2024** — dywidendy reinwestowane z tych lat (wyciągi bez
  sekcji „Dividend (Reinvested)" transakcyjnej, uzupełnione w kroku 19 tylko jako
  loty) dostają teraz też wiersz w rejestrze dywidend, z brutto/podatkiem u źródła
  odtworzonym przy założeniu 35% (jak realnie zmierzone w 2025) — wyraźnie oznaczone
  badge'em „szacunek" na `/dywidendy` i „zawiera szacunki" w sekcji G na `/pit38`,
  nie mieszane bez odróżnienia ze zmierzonymi wartościami.

### Techniczne
- `tax/dividends.py::add_dividend()`: nowy `reinvested_lot_id` (linkuje do już
  istniejącego lotu zamiast tworzyć duplikat) i `notes` (nigdy wcześniej nie
  zapisywane, mimo że kolumna istniała od kroku 13).
- 18 nowych testów, TDD. Migracja bazy v4 (`sales.reported_revenue_pln`/
  `reported_cost_pln`).

## [0.5.1] - 2026-08-11

Poprawki silnika FIFO/importera znalezione podczas diagnozy rozbieżności podatku
(krok 19, `docs/PLAN_KROK_19_tax_lot_fixes.md`) — użytkownik zgłosił, że podatek
pokazany dla sprzedaży z 2025-10-27 (1711,41 zł) różnił się o ~200 zł od kwoty
faktycznie zapłaconej. Śledztwo na realnych 5 wyciągach Computershare wykazało, że
główną przyczyną była nieaktualna suma w ręcznym arkuszu użytkownika (nie błąd
add-onu) — ale po drodze znalezione zostały cztery realne, mniejsze błędy w silniku,
naprawione tutaj niezależnie od tamtej sprawy. **Sprzedaż z 2025-10-27 pozostaje
nietknięta** — jej `sale_allocations` mają zamrożony koszt na zawsze z definicji, więc
te poprawki wpływają tylko na przyszłe sprzedaże/dywidendy i na historię 2022-2024.

### Naprawiono
- **FIFO mogło skonsumować lot nabyty tego samego dnia co sprzedaż lub później** —
  `open_lots()`/`record_sale()` filtrują teraz po `acquired_date <= sale_date`
  (`tax/lots.py`). Wcześniej brak filtra pozwalał przypadkowo zjeść świeżo kupiony
  lot zamiast zgłosić brak pokrycia ze starszych.
- **Dywidendy reinwestowane z lat 2022-2024 nigdy nie stawały się lotami ani wpisami
  w rejestrze dywidend** — te wyciągi nie mają sekcji „Dividend (Reinvested)"
  transakcyjnej (pojawia się dopiero od wyciągu 2025); nowy parser zapasowy
  `parse_vested_dividend_shares()` czyta snapshot „Vested Dividend Shares" tylko gdy
  sekcja transakcyjna jest nieobecna w danym wyciągu — tworzy lot `dividend_drip`
  (koszt/FIFO), sekcja G tych lat pozostaje niepełna (źródło nie ma Gross/Taxes/Fees).
- **Realne wpływy ze sprzedaży zamiast ceny×ilości** — `record_sale()` przyjmuje
  opcjonalne `proceeds_eur` (Sale Price w PDF bywa zaokrąglona do 2 miejsc, co przy
  dużych ilościach akcji dawało kilkuzłotowy błąd). Podłączone automatycznie do
  potwierdzenia Withhold-to-Cover Typu B na `/imports` oraz jako opcjonalne pole w
  formularzu `/lots` „Zarejestruj sprzedaż". Rozwinięty ślad FIFO na `/sales`
  (`sale_allocations`) prorata się teraz z tych samych realnych wpływów, nie z
  nominalnej ceny — bez tego suma per-lot rozjeżdżała się z sumą całej sprzedaży.
- **Brak kontroli krzyżowej salda z BLUEPRINT §3a** — nowa `reconcile_holdings()`
  porównuje sumę wszystkich lotów (minus nierozstrzygnięte sprzedaże Typu B, których
  celowo nie księgujemy automatycznie) z liczbą „Shares" na stronie 1 każdego wyciągu.
  Rozjazd > 2 akcje (tolerancja uwzględnia niższą precyzję źródła zapasowego dywidend)
  trafia do kolejki konfliktów na `/imports` jako nowa pozycja, nie blokuje importu.

### Techniczne
- 22 nowe testy (529 → 551), TDD przez cały czas — każdy błąd miał czerwony test
  przed poprawką.

Piąte wydanie: złotówki na pulpicie, podgląd na żywo przed zapisem, jedna
matematyka dywidendowa, nawigacja w 5 sekcjach (krok 18,
`docs/PLAN_KROK_18_ux_pln.md`) — pełny przegląd wszystkich stron pod kątem
uproszczenia wizualnego i funkcjonalnego.

### Dodano — PLN na pulpicie
- Karta „Portfel": ilość, **nowy kafelek Koszt bazowy**, wartość rynkowa,
  niezrealizowany P&L — każda kwota EUR z drugą linią `≈ X zł` po kursie
  bieżącym (Yahoo/ECB, ten sam co reszta pulpitu).
- Linia pod kartą jawnie rozgraniczająca kurs bieżący (prezentacyjny) od kursu
  NBP zamrożonego używanego w rozliczeniu podatkowym (`/dywidendy`, `/pit38`).
- Bez kursu EUR/PLN w bazie: strona nie pokazuje `None` ani pustego `≈`, tylko
  „kurs EUR/PLN niedostępny”.

### Dodano — podgląd na żywo przed zapisem
- Trzy nowe endpointy JSON: `GET /api/preview/lot`, `/api/preview/sale`,
  `/api/preview/dividend` — zero nowej logiki podatkowej, każdy woła istniejący
  silnik (`fx_nbp.rate_for_event`, `tax/whatif.py::simulate_sale`,
  `tax/dividends.py::compute_dividend_tax_pln`), więc podgląd nigdy nie
  rozjeżdża się z tym, co faktycznie zostanie zapisane. Błędy (brak pokrycia,
  brak kursu NBP, data w przyszłości) wracają jako `{ok: false, error}` z
  HTTP 200, nigdy 500.
- `NT.initFormPreview()` (`static/app.js`) — debounce 400 ms, `AbortController`
  na wyścigi, `.preview-box` startuje `hidden` (formularz działa identycznie
  bez JS jak przed 0.5.0).
- Podpięte na `/lots` (dodanie lotu + rejestracja sprzedaży), `/dividends`
  (dodanie wypłaty, w tym linia „powstanie lot” dla reinwestycji DRIP) i
  `/pit38` (symulacja „co jeśli sprzedam teraz” — wynik bez przeładowania
  strony, fallback GET z query params zostaje).

### Naprawiono — jedna matematyka dywidendowa
- `/dywidendy`: kafelki podsumowania liczone teraz sumowaniem wierszy tabeli
  (kurs NBP zamrożony na Record Date), nie osobnym wywołaniem
  `sensors.dividends_values()` na kursach bieżących — usunięta rozbieżność
  między kafelkami a tabelą na tej samej stronie.
- Kafelek „Yield on cost” liczył koszt bazowy z porzuconych ręcznych pól
  ustawień (zawsze zero po imporcie PDF) — pokazywał trwały `—`. Przełączony
  na `portfoliom.position_values_auto()`, tak jak reszta aplikacji.

### Naprawiono — `/granty` fantomowe wiersze
- `<tr><td colspan="N">{{ realized_details(...) }}</td></tr>` renderował się
  dla KAŻDEJ transzy niezależnie od tego, czy miała zrealizowaną sprzedaż —
  pusty wiersz-widmo przy każdej niezrealizowanej transzy. Warunek przeniesiony
  z treści makra na sam wiersz.
- Dołożony pasek kafelków „Niezvestowane / Następny vesting / Ilość w
  następnym vestingu” (dane już liczone dla sensorów MQTT, dotąd nieobecne w UI).
- „Zrealizowano” dostało EUR jako podlinię obok PLN.

### Zmieniono — nawigacja w 5 sekcjach
- 11 płaskich linków → Pulpit / **Portfel** (Portfel, Loty, Sprzedaże, Granty) /
  **Podatki** (Dywidendy, PIT-38) / **Dane** (Importy, Newsy, Prognozy) /
  Ustawienia. Grupa z aktywną stroną domyślnie rozwinięta.
- `<details class="nav-group">` — bez JS rozwija się natywnie w miejscu,
  pełny fallback; `NT.initNavGroups()` dokłada pływające menu (jedno otwarte
  naraz, klik poza/Escape zamyka).

### Zmieniono — przegląd pozostałych stron
- `/sales`: tabela 10→9 kolumn (kurs NBP i cena EUR przeniesione do
  rozwinięcia — już tam były), przycisk „Cofnij” wystawiony w wierszu głównym
  zamiast schowany w rozwinięciu; kafelki podsumowania schowane przy zerze
  sprzedaży w wybranym roku.
- `/pit38`: akapit PIT/ZG (dosłowny alias kafelków sekcji G) zwinięty do
  jednej linii; sekcja G schowana przy zerze dywidend w roku; usunięty
  redundantny przycisk „Pokaż” obok auto-submitującego selektora roku.
- `/imports`: trzy rozwlekłe akapity → jeden + `<details>`; tabela historii
  7→5 kolumn; surowe repry dictów Pythona w kolejce konfliktów sformatowane
  jako `klucz: wartość`; badge „Sprzedaż zaksięgowana” przeniesiony do nagłówka.
- `/settings`: karta „Podatki” dostała 4 brakujące pola (podatek u źródła
  Finlandia, stawka traktatowa, Belka, domyślny rok podatkowy — dotąd tylko
  odczyt); polityka kosztu przez czytelne etykiety zamiast surowych enumów;
  usunięty numer wersji przeciekający do tytułu karty.
- `/portfolio`: formularz ręczny zwinięty do `<details>`, gdy istnieją loty
  (i tak nieaktywny — dawniej dwa akapity prozy mówiące to samo); dołożone
  linie PLN i kafelek „Całkowity zwrot”.
- `/news`: usunięte martwe zapytanie o `horizon`/`tags` (nigdy nierenderowane);
  dołożona kolumna źródła i legenda kropek „Wpływ”; link do pulpitu.
- `/forecasts`: dołożony kafelek trafności historycznej (dawniej tylko na
  pulpicie); ceny z jednostką EUR; kolumna `Model` przeniesiona do `title`.
- `_alloc_detail.html`: etykiety (`LOT_TYPE_LABELS`/`POLICY_LABELS`) importowane
  bezpośrednio z nowego `templates/_macros.html` zamiast niejawnego kontraktu
  na to, że wołający wcześniej je zdefiniował; guard na pustą listę alokacji.

### Dodano — `templates/_macros.html`
- Wspólne `stat()` (kafelek KPI, bajtowo identyczny z dotychczasową ręczną
  wersją), `tax_disclaimer()` (3 warianty ostrzeżenia ⚠️, dawniej 4 kopie w
  4 plikach), `LOT_TYPE_LABELS`, `POLICY_LABELS` — zero duplikacji etykiet
  między `/lots`, `/sales`, `/pit38`, `/portfolio`, `/settings`.

### Bez zmian
- `tax/*.py` — cała logika podatkowa nietknięta; zmiany są prezentacyjne albo
  wołają istniejące, przetestowane funkcje.
- Schemat bazy, eksporty CSV/XLSX, sensory MQTT (`sensors.py`).

### Testy
- 529 testów (516 + 13 nowych): PLN na pulpicie (w tym degradacja bez kursu),
  regresja podgląd-vs-zapis dla sprzedaży i dywidendy, błędy podglądu jako
  `ok: false` nie 500, rekoncyliacja kafelków dywidend z tabelą, kafelek
  „Yield on cost” po imporcie lotów, brak fantomowych wierszy na `/granty`,
  nawigacja renderuje się bez JS, sekcja G schowana bez dywidend.

## [0.4.0] - 2026-07-29

Czwarte wydanie: pełna szerokość ekranu + skondensowane Sprzedaże i PIT-38
(krok 17, `docs/PLAN_KROK_17_ux.md`) — treść wypełnia cały dostępny ekran zamiast
780px kolumny ze scrollbarem, a dwie najgęstsze strony dają odpowiedź w pierwszym
ekranie zamiast rozwlekłej prozy.

### Zmieniono — pełna szerokość layoutu
- `.main` bez limitu `max-width` (było 900px) — treść skaluje się do pełnej
  szerokości okna na każdej stronie.
- Tabele przestały wymuszać `white-space: nowrap` na wszystkich komórkach —
  kolumny tekstowe (`Źródło`, `Podstawa prawna`, `Reinwestycja`, `Uznany w`) łamią
  się zamiast rozpychać tabelę w poziomy scroll; kolumny liczbowe/daty zachowują
  `nowrap` przez `.num`/`.nowrap`.
- `.grid.stats` z `auto-fill` na `auto-fit` — kafelki KPI realnie rozciągają się
  na szerokim ekranie zamiast zostawiać puste ścieżki siatki.

### Zmieniono — `/sales` jako rejestr transakcji
- Z akordeonu (`<details>` per sprzedaż z dwiema pełnymi tabelami) na rejestr:
  jeden wiersz na sprzedaż z kluczowymi kwotami w kolumnach do porównania,
  rozwijany detal FIFO pod wierszem (klik/Enter/Spacja, wyrenderowany
  serwerowo — zero doładowywania JS-em).
- Nowa karta „Podsumowanie {rok}" — 6 kafelków KPI (sprzedaże, przychód, koszt,
  dochód, podatek, na rękę) liczone wg aktywnej polityki kosztu.

### Zmieniono — `_alloc_detail.html` (współdzielony przez `/sales` i „co jeśli
sprzedam teraz" na `/pit38`)
- Kurs sprzedaży pokazywany RAZ nad tabelą alokacji (wcześniej powtarzał się w
  osobnym wierszu prozy przy KAŻDYM locie).
- Jedna tabela alokacji zamiast dwóch — kurs lotu jako kolumna z `ⓘ` (tooltip +
  link do tabeli NBP), cena nabycia/prowizja w `title` komórki „Lot”.
- Polityki kosztu jako jedna linia zamiast drugiej tabeli.

### Zmieniono — `/pit38` skondensowany do nagłówka deklaracji
- Nowa pierwsza karta „Do wpisania w deklarację” — poz. C (wg aktywnej polityki)
  + sekcja G + kafelek **RAZEM DO ZAPŁATY** (nowe pole `report['total_due_pln']`
  w `tax/pit38.py::annual_report()`).
- „Polityka kosztu” jako 3 kafelki z podatkiem i deltą; przychód/koszt/dochód i
  podstawa prawna przeniesione do zwiniętego `<details>` pod kafelkami.
- Sekcja G scalona z PIT/ZG (i tak jest jej pochodną) w jedną kartę.
- „Co jeśli sprzedam teraz”: formularz w jednej linii, wynik jako pasek KPI,
  rozbicie FIFO domyślnie zwinięte (wcześniej zawsze rozwinięte).
- Ślad obliczeń per lot: wiersze pogrupowane wizualnie po dacie sprzedaży.

## [0.3.0] - 2026-07-29

Trzecie wydanie: pełna przejrzystość rozliczeń (krok 16, `docs/PLAN_KROK_16_transparentnosc.md`) —
każda kwota PLN daje się rozłożyć aż do numeru tabeli NBP, dywidendy dostają jedno źródło prawdy,
granty pokazują wartość zamiast samego harmonogramu, a pulpit ma konfigurowalny wykres.

### Dodano — rozbicie FIFO do numeru tabeli NBP
- **Numer tabeli NBP** (`providers/fx_nbp.py`): migracja v3 dokłada `nbp_rates.table_no`; nowe
  `table_urls()` (link do archiwum nbp.pl + do surowego JSON-a `api.nbp.pl` jako zapasowy,
  zweryfikowany empirycznie) i `backfill_table_numbers()` (dogania wiersze sprzed tego kroku,
  nigdy nie dotyka już zamrożonego kursu).
- **`tax/trace.py`** (nowy moduł): `fx_derivation()` — wyprowadzenie kursu w formacie „zdarzenie →
  D-1 (art. 11a) → ostatnia opublikowana tabela → kurs" jako gotowe zdanie po polsku, bez żadnego
  zapytania do NBP (czyta tylko już zamrożone kolumny). `enrich_allocations()` — dokłada do każdej
  alokacji FIFO dane lotu, oba wyprowadzenia kursu, kwoty EUR (pochodne zamrożonego PLN) i które
  polityki kosztu uznają dany lot; współdzielone przez symulację i sprzedaże zrealizowane.
- Karta „co jeśli sprzedam teraz" na **PIT-38**: pełne rozwijane rozbicie per lot zamiast samej
  sumy podatku.
- Strona **Sprzedaże** (nowa, `/sales`): każda zrealizowana sprzedaż rozwijalna do tego samego
  rozbicia; **cofanie sprzedaży** (`tax/lots.py::reverse_sale`) przywraca `qty_remaining` lotom —
  literówka w formularzu sprzedaży już nie wymaga ręcznej edycji SQLite.
- Eksport CSV/XLSX z **PIT-38**: nowe kolumny (koszt/przychód EUR, numer tabeli NBP lotu i
  sprzedaży) — eksport to teraz ten sam dowód co ekran.

### Dodano — dywidendy: jedno źródło prawdy
- `tax/dividends.py::add_dividend()`: reinwestycja (DRIP) jest teraz **opcjonalna** — formularz
  ręczny na **Dywidendy** przechodzi przez tę samą funkcję co import PDF, więc kurs NBP zamrożony
  na Record Date i (opcjonalny) lot DRIP powstają identycznie niezależnie od źródła wpisu.
- Nowa `backfill_missing_dividend_rates()` dogania dywidendy wpisane ręcznie przed tym krokiem.
- Migracja v3 dokłada `dividends.currency`. Historia na **Dywidendy**: waluta, brutto EUR **i**
  PLN, kurs NBP z numerem tabeli, kolumna reinwestycji (ilość/cena/data lub „gotówka”).
- Sensory MQTT dywidend (`dividends_*`) **bez zmian** — świadomie zostają na bieżącym kursie EUR,
  żeby nie zerwać historii encji w HA; PLN na zamrożonym kursie jest tylko w UI/PIT-38.

### Dodano — granty: wartość, nie tylko harmonogram
- `tax/grants.py::valuation()`: dla każdej transzy — wartość **dziś** (bieżąca cena/kurs, część
  wciąż w portfelu) i wartość **zrealizowana** (cena i kurs NBP z dnia faktycznej sprzedaży, część
  skonsumowana przez `sale_allocations`). Transze jeszcze niedopasowane (`reconcile_vesting`)
  pokazują całość jako prognozę, jawnie oznaczoną.
- Strona **Granty**: kolumny „Wartość dziś EUR/PLN” i „Zrealizowano PLN”, rozwijalna lista sprzedaży
  per transza z kursem NBP.

### Dodano — pulpit: konfigurowalny wykres
- `quotes.py::closes_in_range()`/`prune_intraday()`, nowy endpoint `/api/chart?range=`, joby
  schedulera `refresh_intraday_job` (co `poll_interval_minutes`) i `prune_intraday_job` (cron
  3:00) — zakres **1D** ma wreszcie z czego rysować (Yahoo intraday istniało w kodzie, ale nikt go
  nie wołał). Zakresy 1D/1W/1M/3M/6M/1R/3L/5L/MAX, wybór zapamiętany w `localStorage`.

### Dodano — usprawnienia porządkowe
- Formularze lotu/sprzedaży/dywidendy odrzucają daty przyszłe z czytelnym komunikatem (zamiast
  gołego 500 — NBP zwraca HTTP 400 na przyszłe daty).
- Selektor roku na **PIT-38**: lista lat z rzeczywistymi zdarzeniami zamiast pola liczbowego.

### Klauzula
To kalkulator pomocniczy, nie doradztwo podatkowe. Rozbicie do numeru tabeli NBP służy weryfikacji
liczby, nie zastępuje konsultacji z doradcą — patrz README „Jak zweryfikować kwotę z PIT-38”.

## [0.2.0] - 2026-07-29

Drugie wydanie: pełny silnik podatkowy PIT-38 dla pracowniczego planu akcji Nokii (ESPP + LTI),
zbudowany na podstawie realnych wyciągów Computershare użytkownika. Obejmuje kroki 11-15 z
`docs/BLUEPRINT.md` §3a — od kursów NBP po raport gotowy do wpisania w deklarację.

### Dodano — silnik podatkowy
- **Kursy NBP** (`providers/fx_nbp.py`): kurs średni z ostatniego dnia roboczego poprzedzającego
  zdarzenie (art. 11a ustawy o PIT), z cofaniem do 10 dni wstecz przez weekendy/święta. Raz
  zapisany kurs nigdy nie jest przeliczany ponownie.
- **Loty i FIFO** (`tax/lots.py`, `tax/policy.py`): sprzedaż konsumuje loty metodą FIFO
  (`sale_allocations`), z obsługą sprzedaży częściowej i akcji ułamkowych. Trzy polityki kosztu
  (`own_only`/`own_plus_drip`/`all_at_acquisition`) liczone równolegle z tych samych zapisanych
  alokacji, każda z podstawą prawną — strona **Loty** pokazuje wszystkie trzy obok siebie.
- **Import wyciągów Computershare** (`importers/computershare_pdf.py`): parser PDF (layout-mode
  `pypdf`) sekcji Purchases/Matching Shares/RS AWARD/Dividend Reinvested/Withhold-to-Cover.
  Przyrostowy i idempotentny — ten sam wyciąg wgrany drugi raz daje `rows_unchanged`, nigdy
  duplikatów; rozbieżności trafiają do kolejki konfliktów zamiast cichego nadpisania. Strona
  **Importy**: upload, kolejka konfliktów (w tym ręczne potwierdzenie realnej sprzedaży przy
  Withhold-to-Cover typu B), historia wgrań.
- **Granty ESPP/LTI i vesting** (`tax/grants.py`): harmonogram transz z wyciągów, reconciliation
  dopasowujący loty do transz po dokładnej, jednoznacznej ilości (nigdy nie zgaduje przy
  niejednoznaczności), przypomnienia `vest_reminder_days` przed nadchodzącą datą. Strona
  **Granty** (wyłącznie odczyt).
- **Sekcja G — dywidendy w PLN** (`tax/dividends.py::compute_dividend_tax_pln`): łańcuch
  u źródła → zaliczenie traktatowe → Belka → dopłata w PL / odzysk z Vero, liczony na kursie NBP
  zamrożonym na dzień wypłaty (art. 11a) — w odróżnieniu od istniejącego orientacyjnego kalkulatora
  EUR na bieżącym kursie.
- **Raport PIT-38** (`tax/pit38.py::annual_report`): poz. C (trzy polityki kosztu naraz), sekcja G,
  PIT/ZG, ślad obliczeń per lot (kurs NBP i data osobno dla kosztu lotu i przychodu sprzedaży).
- **„Co jeśli sprzedam teraz"** (`tax/whatif.py::simulate_sale`): symulacja sprzedaży na tej samej
  alokacji FIFO co realna sprzedaż (`tax/lots.py::_plan_fifo`, wydzielona z `_allocate_fifo` bez
  zmiany zachowania), bez żadnego zapisu do bazy.
- Strona **PIT-38**: selektor roku, wszystko powyższe w jednym miejscu, formularz what-if
  (GET/read-only), widok do druku (`?print=1`, PDF przez przeglądarkę), eksport CSV i XLSX
  (`openpyxl`, arkusze Podsumowanie/Ślad per lot/Dywidendy).
- 12 nowych encji MQTT: 5× loty i FIFO, 2× granty (`unvested_qty`, `next_vest_date`), 5× PIT-38 i
  symulacja.

### Klauzula
To kalkulator pomocniczy, nie doradztwo podatkowe. Wartości do PIT-38 potwierdź z własnym
rozliczeniem lub doradcą — add-on pokazuje pełny ślad obliczeń per lot właśnie po to, żeby dało
się to zweryfikować, a nie przyjąć na wiarę.

## [0.1.2] - 2026-07-28

Odporność na niestabilne zewnętrzne źródła po przeglądzie logów produkcyjnych 0.1.1 — dwa
powtarzalne błędy w każdym cyklu `fetch_news` (co 30 min), żaden nie psuł danych, ale marnowały
czas i zaśmiecały logi tracebackami.

### Naprawiono — GDELT (HTTP 429) i router LLM (401/502) bez samoczynnego powrotu
- **GDELT** (`providers/news_gdelt.py`): zmierzone empirycznie z zewnątrz add-onu — 429 to blokada
  na poziomie IP, nie efekt zbyt szybkich ponowień (curl co 6s, powyżej deklarowanego limitu 1/5s,
  i tak dostawał 429). Dodano cooldown: po wyczerpanych ponowieniach (429/502/503) źródło zapisuje
  znacznik w cache HTTP (SQLite, przeżywa restart) i kolejne cykle `fetch_news` pomijają je bez
  sięgania do sieci przez 6h, zamiast bić głową w tę samą blokadę co 30 min.
- **`news.py::aggregate()`**: znane błędy providerów (`QuoteProviderError`) logują się teraz jako
  `WARNING` z krótkim opisem, nie jako `ERROR` z pełnym tracebackiem — realne, nieoczekiwane błędy
  (`logger.exception`) zostają czytelne w logach zamiast tonąć w szumie.
- **Łańcuch AI** (`ratelimit.py` + `ai/provider.py`): istniejący circuit breaker
  (`is_circuit_open`/`record_failure`/`record_success`) był liczony, ale nigdzie nie używany do
  pomijania ogniw — `analyze()` wołało martwe ogniwo (router LLM zwracający naprzemiennie 401/502
  na upstreamie mimo poprawnego klucza, zmierzone na żywo) w każdym cyklu. Teraz po 3 kolejnych
  porażkach ogniwo jest pomijane przez 30 minut, po czym obwód sam się zamyka.

### Zmieniono
- Domyślny `local_llm_model`: `gemini-3.5-flash` → `gemini-3.1-flash-lite` — pod tym samym
  ładunkiem (`score_news`, 15 newsów, pełny schemat) zmierzone 2,5× szybciej (4,4s vs 11s) i 2×
  mniej tokenów (1785 vs 3885), przy tej samej jakości ocen (15/15) i innej trasie upstreamu
  routera (mniej podatnej na obserwowane 401/502).

## [0.1.1] - 2026-07-28

Poprawka błędu widocznego na żywo tuż po 0.1.0 + nowe niezależne źródło ceny.

### Naprawiono — zamrożona cena (price_eur i pochodne)
- Yahoo Finance czasem zwraca najnowszą dzienną świecę z `close: null` (jeszcze niedomknięta) —
  parser (`providers/yahoo.py`) po prostu ją odrzucał zamiast sięgnąć po `meta.regularMarketPrice`
  z tej samej odpowiedzi. Efekt: `price_eur` (i pochodne: `change_pct_day`, `ericsson_price`,
  `omxh25_value`, `eurpln_rate`, `rel_perf_1d_vs_omxh25`, `rel_perf_1m_vs_ericsson`, `beta_60d`,
  `alpha_verdict`, `sma_20/50`, `rsi_14`, `trend`, `last_quote_ts`) potrafiły zamrozić się na
  wiele dni mimo poprawnie działającego pollera co `poll_interval_minutes`.
- Fix: dla **ostatniego** punktu serii, gdy `close` jest puste, podstawiana jest
  `meta.regularMarketPrice` (ts zostaje bucketem dnia, jak dotychczas — bez tworzenia duplikatu
  wiersza). Dziury w środku serii (prawdziwe braki danych, np. święta) nadal pomijane bez zmian.

### Dodano — Avanza jako dodatkowe, niezależne źródło żywej ceny
- Nowy `providers/avanza.py`: publiczne, bezkluczowe API Avanzy (`_api/market-guide/stock/{id}`),
  używane wyłącznie do odświeżania bieżącej ceny instrumentu głównego (nie zastępuje Yahoo jako
  źródła historii/backfillu/benchmarków). Zero nowych zależności w `requirements.txt`.
- Nowa `quotes.refresh_live_price()`: częściowy `UPDATE` samego `close`, zachowujący
  `open`/`high`/`low`/`volume` zebrane przez Yahoo dla tego samego dnia (nie zeruje `day_high`/
  `day_low`/`volume`).
- Nowa opcja `avanza_live_price_enabled` (domyślnie włączona) — wyłącznik awaryjny bez przebudowy
  obrazu, gdyby ten nieoficjalny endpoint kiedyś zmienił kształt lub zablokował ruch. Awaria Avanzy
  nigdy nie przerywa reszty publikacji sensorów (osobny `try/except` w `main.py`).

## [0.1.0] - 2026-07-28

Pierwsze wydanie: śledzenie rynku, warstwa AI, prosty portfel, pełny web UI.

### Rynek i technika
- Kurs NOKIA.HE (Yahoo Finance, backfill 5 lat), cache HTTP w SQLite, rate limiting z circuit breakerem.
- Wskaźniki: SMA 20/50, RSI 14, zmienność 30-dniowa, opis trendu.
- Świadomość sesji giełdowej Helsinki (`binary_sensor.market_open`) do oszczędzania zapytań poza sesją.

### Benchmark i FX
- Ericsson (ERIC-B.ST), OMXH25, ADR (NYSE proxy poza sesją), beta/alfa 60-dniowa.
- Kursy EUR/PLN (prezentacyjne, ECB fallback) i NBP (pod rozliczenie podatkowe w 0.2.0).

### Newsy i sentyment AI
- Agregacja z RSS (Nokia IR, Google News, Kauppalehti/Yle), GDELT, Finnhub, MarketAux; dedup po kanonikalizacji URL + hashu tytułu.
- Łańcuch providerów AI: lokalny `freellmapi` (primary) → Gemini (fallback) → Anthropic (opcjonalnie), z walidacją `response_format`, retry na HTTP 502 i twardym dziennym limitem wywołań.
- Batchowa ocena newsów: sentyment, wpływ, horyzont, teza, tagi.

### Prognozy i rekomendacja AI
- Dzienna analiza po zamknięciu sesji: prognozy 1 tydzień / 1 miesiąc / 12 miesięcy z przedziałem ufności.
- Rekomendacja AI (kup/akumuluj/trzymaj/redukuj/sprzedaj) kontekstowa względem średniej ceny zakupu, z jawnym disclaimerem.
- Backtest trafności prognoz (MAPE) po rozliczeniu każdej prognozy w `target_date`.

### Smart alerty
- 5 rodzajów: spadek sentymentu, gwałtowny ruch kursu, przebicie przedziału prognozy, rozbieżność vs OMXH25, news o wysokim wpływie.
- Histereza i anty-spam (minimalny odstęp per rodzaj alertu), publikacja przez MQTT i `notify`.

### Portfel i dywidendy
- Prosty stan posiadania (ilość + średni koszt) z P&L w EUR i PLN.
- Kalkulator podatku od dywidend: podatek u źródła (Finlandia) → zaliczenie do stawki traktatowej w Polsce → Belka 19% → kwota do odzyskania z fińskiego Vero.
- Schemat bazy od startu przygotowany na loty/granty/vesting (0.2.0) — brak migracji danych przy przejściu na pełne rozliczenie.

### Web UI
- Flask + waitress na ingressie HA, 6 stron: Pulpit, Portfel, Dywidendy, Newsy, Prognozy, Ustawienia.
- Wykres cenowy 90 dni, przycisk „Przeanalizuj teraz”, wybór modelu AI z listy pobranej na żywo z routera.
- Poprawnie działa pod ingress reverse proxy (WSGI `SCRIPT_NAME` middleware + `url_for()` wszędzie — statyki, linki, przekierowania POST).

### MQTT Discovery
- ~55 sensorów + 1 binary_sensor pod jednym urządzeniem „Nokia Tracker”, `object_id` w każdym payloadzie gwarantuje stabilne `entity_id` niezależnie od nazwy encji.

### Znane ograniczenia (dochodzą w 0.2.0)
- Rozliczenie PIT-38 (FIFO, loty, ESPP/LTI vesting, import PDF Computershare) — jeszcze nie zaimplementowane.
- Kalkulator dywidend liczy na bieżących ustawieniach procentowych, nie na zamrożonym kursie NBP z dnia poprzedzającego wypłatę.
- Dashboard Lovelace nie jest dostarczany — web UI dodatku na ingressie jest głównym interfejsem.
