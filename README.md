# Nokia Tracker

Home Assistant add-on — osobisty asystent inwestycyjny dla akcji Nokia (NOKIA.HE, Nasdaq Helsinki).

Śledzi kurs, historię, newsy i sentyment (AI), generuje prognozy z weryfikacją trafności, porównuje
Nokię z benchmarkiem (Ericsson, OMXH25), prowadzi portfel oparty na lotach FIFO i pełne rozliczenie
podatkowe (PIT-38: przychody kapitałowe, dywidendy zagraniczne, PIT/ZG) dla pracowniczego planu akcji
Nokii (ESPP + LTI) na podstawie wyciągów Computershare/EquatePlus, i wystawia wszystko do Home
Assistant przez MQTT Discovery — plus pełny web UI na ingressie.

Pełny projekt architektoniczny: [`docs/BLUEPRINT.md`](docs/BLUEPRINT.md).

**Status:** wydanie **0.17.0** — czwarta fala Roadmapy v2 z [`docs/ROADMAP.md`](docs/ROADMAP.md):
asystent proaktywny (co-pilot). Nowy dzienny job (07:15) spina trzy już policzone warunki
(zbliżający się vesting, niewykorzystana strata z lat ubiegłych + zysk w bieżącym roku,
zbliżająca się dywidenda — okno 30 dni na każdy) w JEDNĄ złączoną wiadomość push przez
`notify.family`, narrowaną przez AI #2 z łańcucha czatu (0.13.0) — zero nowej integracji AI.
Wiadomość zawsze zawiera deterministyczne zdania silnika, niezależnie czy narracja AI się
powiodła. Anti-spam per warunek (30-dniowy cooldown) przez `alerts_log` — ten sam mechanizm co
istniejące alerty progowe. Nowy `GET /api/preview/copilot` do bezpiecznej weryfikacji (bez AI,
bez wysyłki). Vesting w co-pilocie celowo NIE dubluje istniejącego przypomnienia o
`vest_reminder_days` (06:30) — własne okno 30 dni, osobna wiadomość. Telegram (opcjonalny kanał
z roadmapy) odłożony, most wciąż w budowie. Zero migracji, zero nowych sensorów MQTT.

Wcześniej (0.16.0/0.16.1): trzecia fala Roadmapy v2 — metryki ryzyka portfela na **Wynikach**. Nowa karta „Ryzyko portfela”: **Sharpe ratio**,
**zmienność annualizowana** i **maksymalny spadek (drawdown)**, liczone czystym Pythonem (bez
numpy — ta sama zasada co XIRR/TWR z 0.9.0, powód: musl/armv7) na już zmaterializowanej krzywej
wartości portfela (`portfolio_history`), w EUR — ta sama waluta bazowa co TWR, żeby efekt
walutowy EUR/PLN nie zniekształcał miary ryzyka samej pozycji. Annualizacja stałą 252 dni
sesyjne, spójną z tym, że tabela jest budowana wyłącznie z dni notowania. Nowe ustawienie
`risk_free_rate_pct` (statyczna wartość, domyślnie 3%, nie live-fetch). Zastrzeżenie wprost na
karcie: metryki ryzyka dla pojedynczej spółki pracowniczej są z natury gorsze (brak
dywersyfikacji) niż dla zdywersyfikowanego portfela. Zero migracji, zero nowych sensorów MQTT.
**Patch 0.16.1 tego samego dnia:** weryfikacja na produkcji złapała realny błąd — zmienność
liczona naiwnie z `market_value_eur` myliła ruch ceny ze zmianą ilości akcji (vesting/ESPP),
dzień dużego vestingu wyglądał jak +1000% "zwrotu" (produkcja pokazała +1015,8%, niemożliwe
dla realnej akcji). Naprawione netowaniem cashflow, tym samym mechanizmem co
`returns.py::twr()` już używał.

Wcześniej (0.15.0): druga fala Roadmapy v2 — ryzyko koncentracji v2. Dwa dodatki do karty
„Ryzyko koncentracji” na **Planie** (z 0.10.0): **benchmark branżowy 10–15%** (BofA Private
Bank) pokazany obok własnego progu użytkownika, jako nakładka na pasku; **planer
systematycznego wyjścia** (`advisor.exit_plan()`) — „sprzedawaj N akcji miesięcznie/kwartalnie
przez K okresów” → symulacja FIFO rok po roku (podatek netowany realną stratą z lat ubiegłych,
przepadek dopłaty ESPP per okres, koncentracja przed/po planie), bez zapisu do bazy, jak
`espp_plan`/`optimize_sale_timing`. Zero migracji, zero nowych sensorów MQTT.

Wcześniej (0.14.0): pierwsza fala Roadmapy v2 — kalendarz i prognoza dywidend. Rozpoznanie na
realnych danych produkcyjnych obaliło pierwotne założenie roadmapy „Nokia płaci raz w roku” —
realny rytm jest **kwartalny** — i pokazało, że stan posiadania właśnie skoczył
kilkudziesięciokrotnie przez vesting, więc najbliższa wypłata będzie wielokrotnie większa od
ostatniej, a dotąd nic w aplikacji tego nie sygnalizowało. Nowe karty na **Dywidendach**:
**Kalendarz** (zdarzenia potwierdzone/zapowiedziane z ogłoszonego harmonogramu WZA + zdarzenia
szacowane z historii, nigdy oba naraz dla tego samego kwartału), **Ogłoszony harmonogram**
(formularz na całą roczną uchwałę WZA — do 4 rat naraz, z historią ogłoszeń i automatycznym
dopasowaniem do realnej wypłaty po jej zaimportowaniu), **Założenia prognozy** (stawka na akcję
z pasmem niepewności, liczba wypłat rocznie, ile realnych wypłat użyto, ile szacunkowych
wykluczono). Stawka na akcję liczona **wyłącznie z realnych wypłat transakcyjnych** — wiersze
odtworzone z „Vested Dividend Shares” (lata bez sekcji transakcyjnej wyciągu) mają w polu
ilości liczbę akcji kupionych z reinwestycji, nie bazę uprawnioną, więc naiwne liczenie dałoby
stawkę ~150× za wysoką; przy mniej niż 4 realnych wypłatach kalendarz uczciwie nie zgaduje
(pokazuje tylko potwierdzony harmonogram + jawny powód). Podatek liczony istniejącym łańcuchem
sekcji G PIT-38, zero nowej matematyki. 3 nowe sensory MQTT (`next_dividend_date` + atrybuty,
`dividend_next_12m_gross_eur`, `dividend_next_12m_net_pln`).

Wcześniej (0.13.0/0.13.1): szósta fala pierwotnej roadmapy — asystent, czat nad własnymi danymi.
Nowa strona **Asystent** (w grupie „Portfel”, plus pole szybkiego pytania na pulpicie) odpowiada
po polsku na pytania w naturalnym języku — „ile zapłacę podatku sprzedając 200 akcji?”, „kiedy
mam najbliższy vesting?”, „ile zarobiłem?” — trójstopniowo: AI tylko rozpoznaje intencję pytania
(jedna z 11: podatek ze sprzedaży, ile mogę sprzedać, vesting, ile zarobiłem, dywidendy, koszt
sprzedaży teraz, porównanie z benchmarkiem, PIT za rok, straty z lat ubiegłych, koncentracja
majątku, kiedy sprzedać), **Python liczy odpowiedź istniejącym, już przetestowanym silnikiem**
(zero nowej matematyki), a druga AI (opcjonalna, wyłączalna) tylko ubiera policzone liczby w
zdanie — liczby renderuje szablon, nigdy tekst modelu, więc halucynacja kwoty jest strukturalnie
niemożliwa. Przy okazji naprawiony realny błąd: dzienny limit wywołań AI był liczony wspólnie dla
wszystkich ogniw, więc wyczerpanie limitu płatnego `gemini`/`anthropic` blokowało też darmowy
lokalny router `freellmapi` — teraz każde ogniwo ma własną pulę, widoczną (razem ze stanem obwodu
każdego ogniwa) na karcie „Stan AI” na Ustawieniach. Patch 0.13.1 tego samego dnia: schemat
rozpoznania intencji łamał się na Gemini (nullable-union type), naprawione powrotem do wzorca
pojedynczego typu + pominięcia z `required`. 1.0.0 zarezerwowane, zgodnie z pierwotną decyzją z
roadmapy, na wydanie po jednym pełnym sezonie rozliczeniowym na tym silniku — nie od razu po tej
fali.

Wcześniej (0.12.0): piąta fala — UX/mobile + wykresy. Globalny przełącznik waluty PLN/EUR w
nagłówku, tabele zamieniające się w karty poniżej 430px, globalny selektor roku podatkowego
(zastąpił trzy zdublowane kopie), trzy nowe wykresy Chart.js (donut portfela, słupki dywidend
rok po roku, waterfall Poz. C na PIT-38), sekcja „Dziś warto wiedzieć” na pulpicie (deterministy­
czna, bez AI). Przy okazji znaleziony i naprawiony realny błąd: kontrfaktyczny benchmark OMXH25
liczył się w EUR, ale podpisywał i publikował jako PLN (zawyżenie/zaniżenie ~4x) od kroku 25.

Wcześniej (0.11.0): czwarta fala — straty z lat ubiegłych (art. 9 ust. 3-3a ustawy o PIT, silnik
per rok per polityka kosztu, 5-letnie okno odliczeń) i kreator rozliczenia rocznego
(`/pit38/kreator` — checklista samosprawdzająca się z bazy, zamknięcie/odblokowanie roku z
migawką kwoty do zapłaty) oraz optymalizator momentu sprzedaży na `/plan` („dziś czy 2 stycznia”).

Wcześniej (0.10.0): trzecia fala — doradca planu pracowniczego. Nowa strona **Plan**: ile tracę
sprzedając dziś (przepadek dopasowania ESPP z kwotą, nie tylko ostrzeżeniem), harmonogram
vestingu na osi czasu, planer ESPP (wpłata × miesiące × cena → akcje/podatek), ryzyko koncentracji
majątku w akcjach pracodawcy.

Wcześniej (0.9.0): druga fala z roadmapy — wyniki (XIRR, TWR, atrybucja zysku, benchmark). Nowa
strona **Wyniki** (w grupie „Portfel”) pokazuje **XIRR na wpłatach własnych** (stopa zwrotu z
realnej gotówki wydanej na akcje — dopasowanie ESPP i transze LTI liczą się tylko do wartości
końcowej, jako darmowy przypływ, dlatego wynik bywa bardzo wysoki i to jest poprawne) obok
**TWR** (neutralizuje moment wpłat, jedyna miara uczciwie porównywalna z indeksem), **atrybucję
zysku** na pięć składników — zmiana kursu akcji, dopłata ESPP, akcje LTI, dywidendy (gotówka +
DRIP), efekt walutowy EUR/PLN — sumujących się co do grosza z zyskiem całkowitym, **krzywą
wartości portfela** (PLN, od pierwszego lotu) na wykresie razem z **kontrfaktycznym OMXH25**
(te same wpłaty, gdyby poszły w indeks), i tabelę zwrotu rok po roku. 4 nowe sensory MQTT.
Krzywa wartości liczona nocnym jobem (bez sieci, z już zebranych danych), gęsta seria kursów
NBP dociągana przyrostowo osobnym jobem.

Wcześniej (0.8.1): pierwsza fala z roadmapy — kopia zapasowa i przywracanie danych. Strona
**Kopia zapasowa** (w grupie „Dane”) eksportuje pełny zrzut bazy (loty, sprzedaże, granty,
transze, dywidendy + manifest wersji) jako ZIP do pobrania, i pozwala przywrócić z takiego
pliku — zawsze z **podglądem różnicy przed zapisem** (ile wierszy przybędzie/zniknie per
tabela), nigdy nie nadpisując w ciemno. Nocny automat (4:00) zapisuje kopię na
`/share/nokia_tracker/backup/` z rotacją ostatnich 14 dni — chroni przed powtórką znanego
scenariusza (przeinstalowanie add-onu czyści `/data`).

Wcześniej (0.8.0): karta „Portfel” na pulpicie przebudowana na kafelki, dla czytelności. Suma
na samej górze („Wartość całkowita”, dawniej „Razem” na dole, często poza ekranem) nad trzema
równorzędnymi kubełkami — **Wolne** (można sprzedać), **Z ograniczeniem** (widoczny tylko gdy
dotyczy), **Zablokowane** (nienabyte dopasowania ESPP/transze LTI) — każdy z tą samą strukturą
(ilość, kwota **PLN** jako główna, EUR jako druga linia — jedyne miejsce w apce z PLN na
pierwszym planie). Liczby dostały separator tysięcy i ilości skrócone do 2 miejsc po przecinku
(`143 618 zł` zamiast `143618`, `2 887,05 akcji` zamiast `2887.05134`) — pełna precyzja zostaje
tam, gdzie liczy się zgodność co do grosza z wyciągiem (ostrzeżenie o zaległych transzach,
Loty/Granty/PIT-38). Zero zmian w liczbach czy silniku podatkowym — wyłącznie prezentacja.

Wcześniej (0.6.0): pulpit pokazuje **całe** portfolio, nie tylko akcje uwolnione: podział
„W posiadaniu” (z linią wolne/z ograniczeniem, gdy część świeżo kupionych akcji ESPP czeka na
własne dopasowanie — sprzedaż przed jego uwolnieniem oznacza utratę dopłaty 50%) / „Zablokowane”
(nienabyte dopasowania ESPP i transze LTI, z szacunkową wartością i najbliższą datą dostępności,
plus ostrzeżenie o transzach z minioną datą) / „Razem”. Naprawiono też przyczynę źródłową:
importer parsował datę realnej dostępności akcji (`Available from` z wyciągu Computershare) od
kroku 13, ale nigdzie jej nie zapisywał, więc harmonogram liczył zaległość wg daty NABYCIA —
realnie ~4 tygodnie za wcześnie dla ESPP. Jedno źródło prawdy w `tax/grants.py`
(`unvested_summary`, `restricted_own_summary`) zasila teraz zarówno pulpit, jak i istniejące
sensory MQTT — `sensor.nokia_tracker_next_vest_date` pokazuje od teraz datę dostępności, nie
datę nabycia.

Wcześniej (0.5.0): złotówki tam, gdzie się o nich myśli, i podgląd na żywo przy
wpisywaniu: **pulpit** pokazuje każdą kwotę EUR z drugą linią `≈ X zł` po kursie bieżącym
(jawnie odróżnionym od kursu NBP używanego w rozliczeniu), formularze dodania **lotu**,
**sprzedaży** i **dywidendy** liczą kurs NBP i podatek na żywo pod polami — zanim klikniesz
„Dodaj” — tym samym silnikiem, który potem zapisuje dane, więc podgląd nigdy nie kłamie.
**Dywidendy** dostały jedną matematykę zamiast dwóch (kafelki podsumowania liczone teraz z tych
samych zamrożonych kursów NBP co tabela pod nimi). Nawigacja zwinięta z 11 płaskich linków do
5 sekcji (Pulpit / Portfel / Podatki / Dane / Ustawienia — bez JS rozwijają się natywnie).
Przy okazji: naprawiony błąd na **Grantach** (fantomowe puste wiersze przy niezrealizowanych
transzach), **Ustawienia** dostały brakujące pola stawek podatkowych (dotąd tylko do odczytu),
a **Portfel/Importy/Newsy/Prognozy** oczyszczone z powtórzonej prozy i martwych zapytań.
Wcześniej (0.4.0): pełna szerokość ekranu, **Sprzedaże** jako rejestr transakcji (wiersz na
sprzedaż, rozwijany detal FIFO), **PIT-38** z nagłówkiem „ile wpisać w deklarację” (poz. C +
sekcja G + RAZEM DO ZAPŁATY). Wcześniej (0.3.0): pełna przejrzystość rozliczeń — każda kwota PLN
rozkłada się aż do numeru tabeli NBP, zrealizowane sprzedaże z możliwością cofnięcia, dywidendy
z jednym źródłem prawdy, granty z wyceną bieżącą i zrealizowaną, pulpit z konfigurowalnym
zakresem wykresu (1D–MAX). Wcześniej (0.2.0): rynek, AI, portfel oparty na lotach, import
wyciągów Computershare (przyrostowy, idempotentny), pełny silnik podatkowy PIT-38 (trzy polityki
kosztu, sekcja G, PIT/ZG, symulacja „co jeśli sprzedam teraz", eksport CSV/XLSX/PDF).

## Instalacja

Dodaj repozytorium `https://github.com/miczu71/nokia_tracker` jako źródło add-onów w Home Assistant
Supervisor (Ustawienia → Dodatki → Sklep z dodatkami → ⋮ → Repozytoria), zainstaluj i uruchom dodatek.
Wymaga działającego brokera MQTT (`core-mosquitto` domyślnie).

## Web UI

Dodatek wystawia własny interfejs na ingressie (panel „Nokia Tracker” w bocznym menu HA) — to
**główny sposób interakcji** z dodatkiem, dashboard Lovelace nie jest wymagany. Nawigacja
*(od 0.5.0, zaktualizowana 0.21.0)* ma dwa płaskie linki **Konto** (Stan konta) / **Rynek** obok trzech
zwiniętych grup: **Portfel** (Portfel, Loty, Sprzedaże, Granty, Wyniki, Plan, Wypłata, Asystent) /
**Podatki** (Dywidendy, PIT-38, Gotówka) /
**Dane** (Importy, Newsy, Prognozy, Kopia zapasowa) / Ustawienia — grupy
rozwijają się natywnie bez JS (`<details>`), z JS jako pływające menu. W nagłówku *(od 0.12.0)*
globalny przełącznik waluty PLN/EUR (pamięta wybór, działa na wszystkich stronach naraz) i
globalny selektor roku podatkowego (zastąpił trzy osobne kopie na `/pit38`, `/sales`, kreatorze).
Tabele *(od 0.12.0)* poniżej 430px zamieniają się w karty (etykieta + wartość) zamiast przewijać
się poziomo; wybrane tabele (Loty, Dywidendy, Newsy) sortowalne klikiem w nagłówek kolumny.

| Strona | Zawartość |
|---|---|
| **Stan konta** *(od 0.21.0, zastąpiła dawny Pulpit)* | Odpowiedź na „jaki jest mój stan": sticky pasek z wartością portfela i saldem u brokera; karta portfela **(od 0.8.0 jako kafelki: hero „Wartość całkowita” na górze [PLN duże, EUR jako druga linia] nad trzema kubełkami — „Wolne” (można sprzedać), „Z ograniczeniem” (widoczny tylko gdy dotyczy), „Zablokowane” (nienabyte dopasowania ESPP/transze LTI, z najbliższą datą dostępności) — plus pasek wyniku (koszt bazowy/P&L/całkowity zwrot/dywidendy netto), ostrzeżenie o zaległych transzach i jednolinijkowy status uzgodnienia z wyciągiem *(od 0.23.0 — zgodne / N pozycji z rozjazdem z linkiem do Importów / brak wyciągu do porównania)*)**, donut trzech kubełków portfela *(od 0.12.0)*; **11 kwot klikalnych** *(od 0.24.0 — ślad „skąd ta liczba”: rozwinięcie ze składnikami per lot/transza/wpłata, źródłem w bazie (`natural_key`, plik wyciągu gdy zaimportowany po 0.23.0) i formułą; suma składników zawsze zgadza się z wyświetlaną kwotą co do grosza)*; karta „Gotówka i podatek” (skrót salda brokera/wpływów ze sprzedaży/podatku do zapłaty/dywidend, linki do `/gotowka` i `/pit38`); karta „Najbliższe zdarzenia” *(od 0.21.0 — vesting, dywidenda, koniec restrykcji ESPP, termin PIT-38 na jednej osi czasu, posortowane po dacie)*; karta **„Portfel w scenariuszach analityków”** *(od 0.26.0 — wartość dzisiejszej pozycji przy niskiej/średniej/wysokiej cenie docelowej analityków, jawnie oznaczona jako scenariusz cenowy, nie prognoza; ukryta, gdy brak jeszcze danych konsensusu)*; karta „Ile wypłacę?” (skrót do dwukierunkowego kalkulatora **Wypłata**); sekcja „Dziś warto wiedzieć” *(od 0.12.0, deterministyczna — bez AI)* — zmiana kursu dziś, najbliższy vesting, sygnał podatkowy; pole szybkiego pytania do **Asystenta** *(od 0.13.0)* |
| **Rynek** *(od 0.21.0, dawny Pulpit — kurs/wykres/AI bez zmian treści)* | Sticky pasek *(od 0.12.0)* z ceną widoczny cały czas przy przewijaniu; kurs (EUR, **od 0.5.0** z linią `≈ X zł` po kursie bieżącym), zmiana dzienna, sesja, trend, RSI, wykres cenowy z konfigurowalnym zakresem (1D/1W/1M/3M/6M/1R/3L/5L/MAX, wybór zapamiętany), sentyment i briefing AI, rekomendacja AI, prognozy 1w/1m/12m, karta **„Konsensus analityków”** *(od 0.26.0 — niska/średnia/wysoka cena docelowa, liczba analityków, rating, dystans dzisiejszej ceny do średniej, źródło i wiek danych; Yahoo Finance jako główne źródło, stockanalysis.com jako fallback za zgodą `allow_scrape_fallback`)*, ostatnie alerty, przycisk „Przeanalizuj teraz” |
| **Portfel** | Stan posiadania — automatycznie z lotów, z liniami PLN; **od 0.28.0** czysty podgląd, bez formularza ręcznego — loty pochodzą wyłącznie z wyciągów Computershare (Importy) |
| **Loty** | Trzy polityki kosztu obok siebie z podstawą prawną (**od 0.28.0** wyjaśnienie, gdy „Zgłoszona wartość" na Sprzedażach spłaszcza porównanie), tabela wszystkich lotów z kursem NBP zamrożonym per lot; **od 0.28.0** brak formularzy dodawania lotu/rejestrowania sprzedaży — loty i sprzedaże pochodzą wyłącznie z wyciągów Computershare (Importy), sprzedaż wykrytą w PDF księguje jednym klikiem przycisk „Zatwierdź jako sprzedaż" na Importach |
| **Sprzedaże** | Karta „Podsumowanie" z KPI za wybrany rok (przychód/koszt/dochód/podatek/na rękę); rejestr transakcji — jeden wiersz na sprzedaż z kluczowymi kwotami i przyciskiem „Cofnij" *(od 0.5.0 widocznym od razu, nie tylko po rozwinięciu)*, klik rozwija pełne rozbicie FIFO (który lot, ile z niego wzięto, wyprowadzenie kursu NBP nabycia i sprzedaży z linkiem do tabeli, kwoty EUR/PLN); **8 kwot klikalnych** *(od 0.29.0 — ślad „skąd ta liczba", ta sama mechanika co Stan konta/Wypłata; nadpisanie „Zgłoszonej wartości" pokazuje realny ślad FIFO PLUS jawną korektę do wartości zgłoszonej)*; przyciski **„Dokument"/„PDF"** per sprzedaż *(od 0.29.0 — samodzielny dokument dowodowy: pełny ślad FIFO do numeru tabeli NBP łącznie z prowenniencją, do wydruku/archiwum/urzędu skarbowego)* |
| **Granty** | Harmonogram ESPP (Matching Shares) i LTI (RS AWARD, transze pogrupowane per grant) z wyciągów Computershare, pasek kafelków *(od 0.5.0)* niezvestowane/następny vesting, status transz (oczekuje/nabyte/zaległe), **wartość dziś** (bieżąca cena/kurs) i **wartość zrealizowana** (cena i kurs NBP z dnia faktycznej sprzedaży, EUR i PLN) per transza |
| **Wyniki** *(od 0.9.0)* | XIRR na wpłatach własnych i TWR obok siebie, atrybucja zysku na 5 składników (kurs akcji / dopłata ESPP / LTI / dywidendy / efekt EUR-PLN, sumujące się co do grosza), krzywa wartości portfela na wykresie razem z kontrfaktycznym OMXH25 — **przełącznik PLN/EUR *(od 0.12.0)*** przerysowuje wykres i tabelę bez przeładowania strony, widok do druku *(od 0.12.0)*, tabela zwrotu rok po roku, karta ryzyka *(od 0.16.0 — Sharpe ratio, zmienność annualizowana, maksymalny drawdown)* |
| **Plan** *(od 0.10.0)* | Widok do druku *(od 0.12.0)*. Doradca planu pracowniczego — sześć kart: „Ile tracę, sprzedając dziś" (przepadające dopasowanie ESPP proporcjonalnie do sprzedanych sztuk, z nogą podatkową dla sprzedaży całego ograniczonego pakietu), „Harmonogram vestingu" (oś czasu transz oczekujących, kafelki kwartał/rok/przyszły rok, zaległe osobno), „Planer ESPP" (wpłata × miesiące × cena → akcje własne/dopasowania/podatek, z podglądem na żywo i chipami scenariusza cenowego ±20%), „Kiedy sprzedać — dziś czy 2 stycznia" *(od 0.11.0 — różnica podatku po odliczeniu dostępnej straty vs różnica przepadku dopasowania, rekomendacja deterministyczna)*, „Ryzyko koncentracji" (udział akcji pracodawcy w majątku vs próg ostrzeżenia, **od 0.15.0 z nakładką pasma branżowego 10–15%**, BofA Private Bank), „Planer systematycznego wyjścia" *(od 0.15.0 — sprzedaż N akcji miesięcznie/kwartalnie przez K okresów: podatek rok-po-roku netowany dostępną stratą z lat ubiegłych, przepadek dopasowania per okres wygasający po znanej dacie uwolnienia transzy, koncentracja przed/po planie; symulacja bez zapisu do bazy)* |
| **Wypłata** *(od 0.22.0)* | Dwukierunkowy kalkulator wypłaty — przełącznik kierunku: „Potrzebuję X zł netto" (bisekcja po ilości akcji nad silnikiem FIFO, wynik ułamkowy + wariant zaokrąglony w górę do pełnej akcji) albo „Mam N akcji" (brutto/opłaty/koszt FIFO/podatek/na rękę wprost). „Na rękę" liczone modelem ROCZNYM (dochód tej sprzedaży + zrealizowany dochód roku − strata z lat ubiegłych), nie uproszczonym podatkiem pojedynczej sprzedaży jak na PIT-38 — ta sama zasada co porównanie dat na Planie. Pokazuje osobno: przepadające dopasowanie ESPP (nie odjęte od „na rękę" — utrata akcji ≠ przepływ gotówki), koncentrację przed/po, porównanie z sprzedażą 2 stycznia, pełny ślad FIFO do numeru tabeli NBP. **9 kwot klikalnych** *(od 0.24.0 — ślad „skąd ta liczba", ta sama mechanika co Stan konta; wynik bisekcji oznaczony jako taki, nie udaje sumy)*. Opłata brokera domyślnie z Ustawień, edytowalna. Przyciski **„Dokument (HTML/PDF)"** *(od 0.29.0 — dokument dowodowy symulacji: parametry wejściowe dosłownie + query string do odtworzenia wyniku + pełny ślad, z jawnym zastrzeżeniem, że to projekcja na stan lotów z dnia wygenerowania, nie zdarzenie zgłoszone)* |
| **Asystent** *(od 0.13.0)* | Pytanie w naturalnym języku polskim → odpowiedź licząca istniejący silnik aplikacji (zero nowej matematyki), AI tylko rozpoznaje intencję i (opcjonalnie, wyłączalnie) ubiera policzone liczby w zdanie — nigdy odwrotnie. Chip „Zrozumiałem: …” nad odpowiedzią, link do strony ze szczegółami, historia ostatnich pytań, pasek „Stan AI” (aktywne ogniwo, ile zostało z dziennego limitu). Formularz działa bez JS (POST-redirect-GET) |
| **Dywidendy** | Słupki „rok po roku" (brutto vs netto) *(od 0.12.0)*; **od 0.28.0** brak formularza ręcznego dodania wypłaty — dywidendy pochodzą wyłącznie z wyciągów Computershare (Importy); jedno źródło prawdy z kursem NBP zamrożonym na Record Date, kafelki podsumowania **w PLN** z EUR jako podlinią *(od 0.5.0 — dawniej licznik EUR na kursach bieżących nie zgadzał się z tabelą poniżej)*, historia (sortowalna *od 0.12.0*) z kwotami EUR **i** PLN, numerem tabeli NBP i kolumną reinwestycji, **Kalendarz dywidend** *(od 0.14.0 — wykres + tabela zdarzeń potwierdzone/zapowiedziane/szacowane, horyzont 1/3/5 lat)*, **Ogłoszony harmonogram** *(od 0.14.0 — formularz na całą roczną uchwałę WZA, do 4 rat naraz, automatyczne dopasowanie do realnej wypłaty — zostaje, to prognoza z ogłoszenia WZA, nie dane z wyciągu)*, **Założenia prognozy** *(od 0.14.0 — stawka na akcję z pasmem, liczba wypłat rocznie, ile realnych/szacunkowych wypłat użyto)* |
| **Gotówka** *(od 0.20.0)* | Księga gotówki — model odczytu nad `sales`/`dividends`/PIT-38, zero nowej matematyki podatkowej. Karta „Saldo u brokera” (wpis ręczny — wyciąg Computershare nie zawiera pola salda gotówkowego, sprawdzone empirycznie; historia odczytów z wiekiem, ostrzeżenie po 30 dniach bez aktualizacji); „Wpływy ze sprzedaży” (rok + narastająco, liczone z realnego `revenue_pln`/kursu NBP zapisanego przy sprzedaży, nie z ceny nominalnej — nie gubi override „Sale Proceeds”); „Podatek PIT-38” (należny vs faktycznie zapłacone wpłaty, saldo, termin 30.04); „Dywidendy — reinwestowane, bezgotówkowe” (wszystkie dywidendy w produkcji są DRIP — przychód podatkowy owszem, ale zerowy wpływ gotówki, pokazane osobno i jawnie oznaczone) |
| **Importy** | Upload wyciągu Computershare (PDF); karta **„Uzgodnienie z wyciągiem”** *(od 0.23.0)* — tabela pozycji (akcje, transze oczekujące RSU, suma, zakupy ESPP i dywidendy w okresie wyciągu) z wartością z PDF, wartością zrekonstruowaną z bazy NA DZIEŃ wyciągu (nie stanem bieżącym — przeliczana na żądanie przy każdym wejściu na stronę, z zapisanego snapshotu, bez ponownego wgrywania PDF), różnicą i statusem zgodne/rozjazd/brak danych; kolejka konfliktów (rozbieżności vs poprzedni import, w tym potwierdzenie realnej sprzedaży Withhold-to-Cover i dedykowane podsumowanie rozjazdu salda), historia importów |
| **PIT-38** | Karta „Do wpisania w deklarację" (poz. C + sekcja G + kafelek RAZEM DO ZAPŁATY) jako pierwszy ekran; waterfall Poz. C *(od 0.12.0 — przychód→koszt→dochód→strata odliczona (informacyjnie)→podatek→na rękę)*; niżej: 3 kafelki polityk kosztu (podstawa prawna w zwiniętym rozbiciu), sekcja G scalona z PIT/ZG (schowana, gdy brak dywidend w roku), symulacja „co jeśli sprzedam teraz" *(od 0.5.0 z wynikiem na żywo bez przeładowania strony)*, ślad obliczeń per lot pogrupowany po dacie sprzedaży, eksport CSV/XLSX (kwoty EUR + numery tabel) / widok do druku, kreator rozliczenia rocznego *(od 0.11.0 — `/pit38/kreator`, checklista samosprawdzająca się z bazy)*, karta strat z lat ubiegłych z linkiem do kreatora; przycisk **„Dokumentacja (HTML/PDF)"** *(od 0.29.0 — pełne dossier za rok: Poz. C w trzech politykach, Sekcja G, PIT/ZG, strata z lat ubiegłych, załącznik — rejestr sprzedaży ze śladem per lot łącznie z prowenniencją; powyżej 200 alokacji w roku pokazuje tylko sumy per sprzedaż z odnośnikiem do pełnego śladu każdej z osobna)* |
| **Newsy** | Lista zebranych newsów z ocenami AI (sentyment, wpływ, teza), kolumna źródła *(od 0.5.0)*, sortowanie klikiem w nagłówek i „Pokaż więcej" *(od 0.12.0 — pierwsze 20 z 200)* |
| **Prognozy** | Kafelek trafności historycznej AI (MAPE) *(od 0.5.0)*, historia prognoz 1w/1m/12m vs zrealizowana cena (EUR), kolumna **„Źródło”** *(od 0.26.0 — AI / Analityk, ta sama tabela i to samo rozliczanie MAPE dla obu, konsensus analityków zapisywany jako nowy wiersz tylko przy zmianie targetu)* |
| **Kopia zapasowa** *(od 0.8.1)* | Eksport pełnego zrzutu bazy (ZIP: `nokia.db` + manifest + CSV lotów/sprzedaży/grantów/transz/dywidend), przywracanie z podglądem różnicy per tabela przed zapisem (nigdy nie nadpisuje w ciemno), informacja o ostatniej kopii nocnej i liczbie nierozstrzygniętych konfliktów importu, karta **„Spójność danych”** *(od 0.18.0 — 14 niezmienników nad `lots`/`sales`/`dividends`/`vests`/`import_conflicts`/stratami z lat ubiegłych + rodzina „uzgodnienie z wyciągiem” od 0.23.0 *(od 0.27.0 — `duplicate_match_release`: lot snapshotu „Vested Matching Shares” i lot puli Withhold-to-Cover na tę samą datę uwolnienia dopasowań ESPP, to samo zdarzenie zaksięgowane dwa razy)*, sprawdzane też co noc o 6:35; **od 0.25.0** push na telefon tylko dla znalezisk wagi `error` — `warning` (np. znany rozjazd uzgodnienia) zostaje widoczny na karcie i w logu alertów, bez codziennego powiadomienia)* |
| **Ustawienia** | Łańcuch AI (primary/fallback, wybór modelu z listy pobranej z routera), progi alertów, usługa powiadomień, polityka kosztu nabycia, **stawki podatkowe** *(od 0.5.0 — podatek u źródła Finlandia, stawka traktatowa, Belka, domyślny rok podatkowy; dawniej tylko do odczytu)*, **doradca planu pracowniczego** *(od 0.10.0 — reszta majątku poza akcjami pracodawcy w PLN i próg ostrzeżenia o koncentracji, dla karty „Ryzyko koncentracji" na Plan)*, **asystent** *(od 0.13.0 — włącz/wyłącz, włącz/wyłącz narrację AI [1 zamiast 2 wywołań na pytanie], osobny dzienny limit dla darmowego lokalnego routera)*, karta **„Stan AI”** *(od 0.13.0 — per ogniwo: wywołania/tokeny dziś, ile zostało z limitu, stan obwodu, ostatni błąd; osiągalność lokalnego routera freellmapi)* |

## Odporność na niestabilne źródła

Newsy i AI ciągną z zewnętrznych usług, których dostępność nie jest gwarantowana. Od 0.1.2:

- **GDELT** (`providers/news_gdelt.py`): po wyczerpaniu ponowień na HTTP 429/502/503 źródło
  wchodzi w 6-godzinny cooldown (jeden zapis do cache HTTP w SQLite, przeżywa restart dodatku) —
  kolejne cykle `fetch_news` pomijają je bez sięgania do sieci, aż cooldown wygaśnie samoistnie.
  Znane błędy providera logują się jako `WARNING`, nie jako `ERROR` z tracebackiem.
- **AI tylko przez router `freellmapi`** *(od 0.30.0, `ai/provider.py`)*: dodatek nie trzyma
  kluczy Gemini ani Anthropic. Fallback między dostawcami robi sam router. `ai_primary` = `local`
  albo `off` (AI wyłączone). Router ma circuit breaker: po 3 kolejnych porażkach z rzędu jest
  pomijany przez 30 minut zamiast wywoływany (i ponawiany) w każdym cyklu ocen newsów. Po 30
  minutach obwód sam się zamyka. *(od 1.2.2)* Model można ustawić na nazwany łańcuch routera
  (`auto:<profil>`): router sam przechodzi na kolejny model, gdy jeden wyczerpie limit (429), a lista
  na Ustawieniach nie ostrzega przed takim wyborem. Opcja add-onu `local_llm_model` jest czytana tylko
  przy pierwszym starcie; potem model zmienia się wyłącznie na stronie Ustawienia.
- **Dzienny limit AI** — `ai_max_calls_per_day_local` na Ustawieniach (0 = bez limitu).
- **Konsensus analityków** *(od 0.26.0, `providers/yahoo_analyst.py`)* — Yahoo Finance
  `quoteSummary` wymaga pary cookie+crumb (w odróżnieniu od `providers/yahoo.py`, którego API
  cenowe działa bez autoryzacji); crumb wygasający w trakcie (HTTP 401) dostaje jeden ponowny
  pełny handshake, nie zwykły retry. Przy trwałej awarii i włączonym `allow_scrape_fallback`
  (Ustawienia) źródłem zapasowym jest parsowanie strony stockanalysis.com — świadomie
  wyłączone domyślnie, bo to niedokumentowany HTML, który może zmienić strukturę bez
  zapowiedzi. Awaria obu źródeł pokazuje „brak danych” z wiekiem ostatniego znanego odczytu,
  nigdy starą liczbę udającą świeżą.

## Silnik podatkowy PIT-38

**Od roku 2026** raport ma układ formularza: przychód brutto i prowizja w kosztach, kwoty do wpisania
w pełnych złotych z numerami pozycji (wg wzoru PIT-38 (18) za 2025 i 2026), PIT/ZG oznaczony jako niewymagany (art. 13
ust. 5 umowy Polska–Finlandia). Lata do 2025 włącznie liczą się i wyświetlają jak dotąd. Rok i kurs NBP
dywidendy pochodzą od record date, bo wyciągi Computershare nie zawierają daty wypłaty.

Od 2026 strona „PIT-38” ma też kartę **„Jak wypełnić PIT-38”** (także w widoku do druku): co sprawdzić przed
wypełnieniem, kwoty w kolejności pozycji formularza, czego nie wpisywać i co zrobić po wysłaniu.

Od 2026 kwotą do zapłaty (także na stronie „Gotówka” i przy zamknięciu roku) jest poz. 51 w pełnych złotych.
Strona, dokumentacja i eksporty ostrzegają, gdy kwot nie należy przepisywać bez sprawdzenia: dywidenda bez
kursu NBP, odliczona strata większa niż dochód, sprzedaż z ręcznie wpisanym tylko przychodem albo tylko
kosztem, rok po 2026.

> **To kalkulator pomocniczy, nie doradztwo podatkowe.** Wartości do PIT-38 potwierdź z własnym
> rozliczeniem lub doradcą. Add-on pokazuje **jak** policzył każdą liczbę (rozwijany ślad obliczeń
> per lot na stronie „PIT-38"), żeby dało się to zweryfikować, a nie przyjąć na wiarę.

Kursy walut przelicza się kursem średnim NBP **z ostatniego dnia roboczego poprzedzającego**
zdarzenie (art. 11a ustawy o PIT) — zamrożonym raz na zawsze w momencie zapisu, nigdy nie
przeliczanym ponownie. Loty konsumowane są metodą FIFO. Programy motywacyjne (ESPP, LTI) mają
opodatkowanie odroczone do zbycia (art. 24 ust. 11-12a) — stąd trzy równoległe polityki kosztu
uznanego przy sprzedaży, liczone naraz i pokazywane obok siebie:

| Polityka | Koszt uznany | Uzasadnienie |
|---|---|---|
| `own_only` | tylko akcje kupione za własne pieniądze | Za pozostałe nic nie zapłacono, opodatkowanie odroczono do zbycia — nie ma czego odliczyć |
| **`own_plus_drip`** (domyślna od 1.1.0) | własne + reinwestowane dywidendy (DRIP) | DRIP kupuje się za pieniądze już opodatkowane jako dywidenda |
| `all_at_acquisition` | wszystkie loty w wartości z dnia nabycia | Dopuszczalne TYLKO jeśli wartość dokładki/LTI była wykazana jako przychód ze stosunku pracy (PIT-11) |

Nowa domyślna dotyczy świeżych instalacji. Istniejąca instalacja zachowuje politykę zapisaną w bazie;
zmienia się ją w **Ustawieniach**, co przelicza też widoki lat wcześniejszych.

Sekcja G (dywidendy zagraniczne) liczy łańcuch: podatek pobrany u źródła w Finlandii (35% bez
uproszczonej procedury) → zaliczenie w Polsce ograniczone do stawki traktatowej (15 pp) → Belka
(19%) → dopłata w PL i kwota do odzyskania z fińskiego Vero — **w PLN, na kursie NBP zamrożonym na
dzień wypłaty dywidendy**, nie na kursie bieżącym.

Strona **PIT-38** dodaje symulację „co jeśli sprzedam teraz" (ta sama alokacja FIFO co realna
sprzedaż, żaden zapis do bazy) i eksporty: CSV, XLSX (arkusze: Podsumowanie / Ślad per lot /
Dywidendy) oraz widok do druku (PDF przez przeglądarkę).

### Jak zweryfikować kwotę z PIT-38 krok po kroku (0.4.0)

Żadna kwota w PLN nie jest czarną skrzynką — da się ją rozłożyć aż do numeru tabeli NBP:

1. Otwórz **Sprzedaże** (albo kartę „co jeśli sprzedam teraz" na **PIT-38**) i kliknij interesującą
   Cię sprzedaż w rejestrze, żeby rozwinąć jej detal.
2. Dla każdego skonsumowanego lotu widać: ile z niego wzięto (FIFO — najstarszy pierwszy), cenę
   nabycia i sprzedaży w EUR, oraz **wyprowadzenie obu kursów NBP** w formacie „dzień zdarzenia →
   dzień roboczy poprzedzający (art. 11a) → ostatnia opublikowana tabela → kurs", z linkiem do
   archiwum NBP i do surowego JSON-a API (`api.nbp.pl`) jako źródła zapasowego.
3. Kwoty EUR obok PLN są **pochodną** już zamrożonego PLN (`PLN ÷ kurs`), więc zawsze się zgadzają
   z tym, co zapisano w bazie w momencie zdarzenia — nie przelicza się niczego na nowo.
4. Na dole rozwinięcia: „ile finalnie dostaję" — przychód, koszt, dochód, podatek wg aktywnej
   polityki i kwota na rękę w PLN (oraz orientacyjnie w EUR, po kursie sprzedaży).
5. Eksport CSV/XLSX z **PIT-38** zawiera te same kolumny (EUR, numer tabeli NBP) — to ten sam
   dowód co ekran, nie jego uboższa wersja.

To narzędzie pomocnicze, nie doradztwo podatkowe — powyższe służy weryfikacji liczby, nie zastępuje
konsultacji z doradcą podatkowym.

## Encje MQTT Discovery

Wszystkie encje są pod urządzeniem **Nokia Tracker** i mają prefiks `sensor.nokia_tracker_*`
(potwierdzone na żywym Supervisorze — `object_id` w każdym payloadzie discovery gwarantuje ten
prefiks niezależnie od nazwy encji).

### Rynek

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_price_eur` | Kurs NOKIA.HE (EUR) |
| `sensor.nokia_tracker_price_pln` | Kurs w PLN (przelicznik po bieżącym `eurpln_rate`) |
| `sensor.nokia_tracker_change_pct_day` | Zmiana dzienna (%) |
| `sensor.nokia_tracker_change_abs_day` | Zmiana dzienna (EUR) |
| `sensor.nokia_tracker_day_high` / `_day_low` | Maks./min. dnia |
| `sensor.nokia_tracker_prev_close` | Poprzednie zamknięcie |
| `sensor.nokia_tracker_volume` | Wolumen |
| `sensor.nokia_tracker_week52_high` / `_week52_low` | Maks./min. 52 tygodni |
| `sensor.nokia_tracker_market_state` | Stan sesji (opisowo) |
| `sensor.nokia_tracker_last_quote_ts` | Znacznik czasu ostatniego notowania |
| `sensor.nokia_tracker_adr_price_usd` | Kurs ADR (NYSE, proxy poza sesją helsińską) |
| `sensor.nokia_tracker_spread_vs_adr` | Rozbieżność kurs vs ADR |
| `binary_sensor.nokia_tracker_market_open` | Czy sesja w Helsinkach jest otwarta |

### Technika i benchmark

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_sma_20` / `_sma_50` | Średnie kroczące |
| `sensor.nokia_tracker_rsi_14` | RSI (14 okresów) |
| `sensor.nokia_tracker_volatility_30d_pct` | Zmienność 30-dniowa |
| `sensor.nokia_tracker_trend` | Opis trendu (silny wzrost…silny spadek) |
| `sensor.nokia_tracker_ericsson_price` | Kurs Ericsson (ERIC-B.ST) |
| `sensor.nokia_tracker_omxh25_value` | Wartość indeksu OMXH25 |
| `sensor.nokia_tracker_eurpln_rate` | Kurs EUR/PLN (bieżący, prezentacyjny) |
| `sensor.nokia_tracker_rel_perf_1d_vs_omxh25` | Względna siła 1D vs OMXH25 |
| `sensor.nokia_tracker_rel_perf_1m_vs_ericsson` | Względna siła 1M vs Ericsson |
| `sensor.nokia_tracker_beta_60d` | Beta 60-dniowa vs OMXH25 |
| `sensor.nokia_tracker_alpha_verdict` | Werdykt: specyficzne dla spółki / trend rynkowy / mieszane |

### AI — newsy, sentyment, prognozy, rekomendacja

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_sentiment_score` / `_sentiment_label` | Sentyment newsów 24h |
| `sensor.nokia_tracker_impact_score` | Średni wpływ newsów 24h |
| `sensor.nokia_tracker_news_count_24h` | Liczba newsów w 24h |
| `sensor.nokia_tracker_top_news` | Najważniejszy news (stan); pełna lista 5 najważniejszych z ocenami w atrybucie `items` |
| `sensor.nokia_tracker_daily_briefing` | Etykieta briefingu dziennego; pełny tekst (`text`), wersja TTS (`tts_text`), `key_risks`, `sentiment_avg`, `verdict`, `model`, `generated_at` w atrybutach |
| `sensor.nokia_tracker_ai_recommendation` | Rekomendacja (kup/akumuluj/trzymaj/redukuj/sprzedaj); `reason_pl`, `confidence`, `disclaimer` w atrybutach |
| `sensor.nokia_tracker_forecast_1w_eur` / `_1m_eur` / `_12m_eur` | Prognozy cenowe; `ci_low`, `ci_high`, `confidence`, `model`, `generated_at` w atrybutach |
| `sensor.nokia_tracker_forecast_accuracy_pct` | Trafność ostatnich rozliczonych prognoz AI (100 − MAPE) |
| `sensor.nokia_tracker_analyst_target_mean_eur` *(od 0.26.0)* | Konsensus analityków — średnia cena docelowa (EUR); `low`, `high`, `n_analysts`, `rating`, `source` (yahoo/stockanalysis), `as_of_date` w atrybutach |
| `sensor.nokia_tracker_ai_provider_active` | Stan AI: `local` (ostatnie wywołanie routera udane) albo `off` |
| `sensor.nokia_tracker_ai_calls_today` | Liczba wywołań AI dzisiaj (licznik dzienny) |

### Portfel

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_position_qty` | Ilość posiadanych akcji |
| `sensor.nokia_tracker_avg_cost_eur` | Średni koszt zakupu (EUR/akcję) |
| `sensor.nokia_tracker_cost_basis_eur` / `_cost_basis_pln` | Koszt bazowy pozycji |
| `sensor.nokia_tracker_market_value_eur` / `_market_value_pln` | Wartość rynkowa pozycji |
| `sensor.nokia_tracker_unrealized_pnl_eur` / `_pln` | Niezrealizowany zysk/strata |
| `sensor.nokia_tracker_unrealized_pnl_pct` | Niezrealizowany zysk/strata (%) |
| `sensor.nokia_tracker_total_return_pct` | Całkowity zwrot (z dywidendami) |

### Dywidendy i podatki (kalkulator orientacyjny — patrz klauzula niżej)

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_dividends_gross_eur` | Suma dywidend brutto |
| `sensor.nokia_tracker_dividends_net_eur` | Suma netto (po podatku u źródła w Finlandii) |
| `sensor.nokia_tracker_withholding_paid_eur` | Podatek pobrany u źródła |
| `sensor.nokia_tracker_pl_tax_due_eur` | Dopłata w Polsce (Belka 19% − zaliczenie do stawki traktatowej) |
| `sensor.nokia_tracker_reclaimable_from_finland_eur` | Kwota do odzyskania z fińskiego Vero (nadpłacone ponad stawkę traktatową) |
| `sensor.nokia_tracker_dividend_yield_on_cost_pct` | Stopa dywidendy na koszcie |

> **Klauzula:** te encje liczą na **bieżących** ustawieniach procentowych (stawka traktatowa, Belka)
> i bieżącym kursie EUR/PLN — orientacyjny podgląd, nie pełne rozliczenie. Wersja liczona na kursie
> NBP zamrożonym na dzień wypłaty (zgodna z art. 11a) jest w grupie „PIT-38 i symulacja" niżej oraz
> na stronie web UI **PIT-38**. To narzędzie pomocnicze, nie doradztwo podatkowe; wartości potwierdź
> z własnym rozliczeniem lub doradcą przed wpisaniem do deklaracji.

### Kalendarz dywidend *(od 0.14.0)*

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_next_dividend_date` | Data najbliższego zdarzenia (potwierdzone/zapowiedziane z harmonogramu lub szacowane z historii); `gross_per_share_eur`, `entitled_qty`, `gross_eur`, `certainty`, `instalment` w atrybutach |
| `sensor.nokia_tracker_dividend_next_12m_gross_eur` | Suma brutto zdarzeń w kolejnych 12 miesiącach |
| `sensor.nokia_tracker_dividend_next_12m_net_pln` | Suma na rękę (PLN, po kursie bieżącym) w kolejnych 12 miesięcy — `unknown` bez kursu EUR/PLN |

### Loty i FIFO

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_lots_total_qty` | Suma otwartych lotów (wszystkie typy) |
| `sensor.nokia_tracker_lots_open_count` | Liczba otwartych lotów; podział per typ w atrybucie `by_type` |
| `sensor.nokia_tracker_lots_cost_basis_pln` | Koszt bazowy otwartych lotów wg aktywnej polityki kosztu |
| `sensor.nokia_tracker_realized_income_pln` | Zrealizowany dochód ze sprzedaży w bieżącym roku podatkowym |
| `sensor.nokia_tracker_realized_tax_pln` | Podatek od zrealizowanego dochodu (19%, wg aktywnej polityki) |

### Granty ESPP/LTI

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_unvested_qty` | Suma transz jeszcze nie uwolnionych (status `pending`) — **od 0.25.0** transza wydana w zbiorczym locie Withhold-to-Cover (`pooled_lot_id`) liczy się jako uwolniona, nie `pending`; dotąd sensor był zawyżony o taką transzę |
| `sensor.nokia_tracker_next_vest_date` | **Od 0.6.0:** najbliższa przyszła data DOSTĘPNOŚCI (`Available from` z wyciągu, nie data nabycia `Vesting Date` — realnie ~4 tygodnie później dla ESPP); ilość w atrybucie `next_vest_qty` |

### PIT-38 i symulacja

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_pit38_income_pln` | Dochód kapitałowy w roku podatkowym wg aktywnej polityki kosztu |
| `sensor.nokia_tracker_pit38_tax_pln` | Podatek 19% od dochodu kapitałowego (poz. C) |
| `sensor.nokia_tracker_pit38_dividend_due_pln` | Dopłata w PL od dywidend (sekcja G), na kursie NBP zamrożonym per wypłata |
| `sensor.nokia_tracker_pit38_reclaimable_pln` | Kwota do odzyskania z fińskiego Vero (sekcja G), w PLN |
| `sensor.nokia_tracker_whatif_sell_all_tax_pln` | Podatek, gdyby dziś sprzedać całą otwartą pozycję po cenie bieżącej — `unknown` bez otwartych lotów/ceny |

### Wyniki *(od 0.9.0)*

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_xirr_own_pct` | Roczna stopa zwrotu (XIRR) na gotówce realnie wydanej na akcje własne — dopasowanie ESPP/LTI liczy się tylko do wartości końcowej |
| `sensor.nokia_tracker_twr_pct` | Time-weighted return — neutralizuje moment wpłat, jedyna miara porównywalna z indeksem wprost |
| `sensor.nokia_tracker_fx_effect_pln` | Część zysku wynikająca WYŁĄCZNIE ze zmiany kursu EUR/PLN od dnia nabycia każdego lotu do dziś |
| `sensor.nokia_tracker_benchmark_omxh25_counterfactual_pln` | Wartość dziś, gdyby te same wpłaty własne (co do dnia i kwoty) poszły w OMXH25 zamiast Nokii |

Ryzyko portfela *(od 0.16.0)* — Sharpe ratio, zmienność annualizowana i maksymalny drawdown na
karcie „Ryzyko portfela" na Wynikach; brak nowych sensorów MQTT dla tej fali, tylko UI.

### Doradca planu pracowniczego *(od 0.10.0)*

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_forfeit_value_pln` | Wartość dopasowania ESPP, które przepadłoby sprzedażą dzisiaj wszystkich akcji własnych objętych ograniczeniem (proporcjonalnie do sprzedanych sztuk) — `unknown` bez ceny/kursu |
| `sensor.nokia_tracker_concentration_pct` | Udział akcji pracodawcy (wartość rynkowa + oczekujące dopasowania) w łącznym majątku — `unknown`, dopóki „Reszta majątku" na Ustawieniach jest zerem |
| `sensor.nokia_tracker_vest_this_year_qty` | Suma transz oczekujących z efektywną datą dostępności w bieżącym roku kalendarzowym — liczona zawsze, niezależnie od ceny |

### Straty z lat ubiegłych *(od 0.11.0)*

| Encja | Opis |
|---|---|
| `sensor.nokia_tracker_loss_available_pln` | Suma dostępnych strat z ostatnich 5 lat pod aktywną polityką kosztu, jeszcze nieodliczonych |
| `sensor.nokia_tracker_loss_used_this_year_pln` | Suma jawnie zarejestrowanych odliczeń w bieżącym roku podatkowym (przez kreator rozliczenia) |

### Powiadomienia proaktywne — asystent / co-pilot *(od 0.17.0)*

Codziennie o 07:15 (`copilot_time`) dodatek sprawdza trzy warunki (zbliżający się vesting,
niewykorzystana strata z lat ubiegłych + zysk w bieżącym roku, zbliżająca się dywidenda — okno
30 dni na każdy) i — jeśli którykolwiek jest aktywny — wysyła JEDNĄ złączoną wiadomość przez
`notify.family`, narrowaną przez AI (opcjonalnie, zawsze z deterministycznym zdaniem silnika w
tle). Anti-spam: 30-dniowy cooldown per warunek (`copilot_min_interval_days`), więc jedna
transza/dywidenda nudge'uje raz, nie codziennie. Wyłączenie: `copilot_enabled: false` w opcjach
add-onu. Podgląd bez wysyłki: `GET /api/preview/copilot`. Brak nowych sensorów MQTT — to funkcja
czysto powiadomieniowa.

## Serwisy

Dodatek nie rejestruje własnych usług Home Assistant (`services.yaml`) — sterowanie odbywa się
przez web UI na ingressie (formularze portfela/dywidend, przycisk „Przeanalizuj teraz”) oraz przez
opcje konfiguracyjne Supervisora.

## Licencja

Do ustalenia.

Nazwa i logo Nokia są znakami towarowymi Nokia Corporation; ten add-on nie jest powiązany z Nokią ani przez nią wspierany.
