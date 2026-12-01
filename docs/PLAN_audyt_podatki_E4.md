# E4 — karta „Jak wypełnić PIT-38” (lata od 2026)

Źródła (sprawdzone 2026-12-01):
- wzór PIT-38 (18), MF podaje go jako obowiązujący za 2025 i 2026: https://www.gov.pl/web/finanse/pit-38
- broszura do PIT-38 za 2025: https://www.podatki.gov.pl/media/g5ebnm2e/broszura-do-pit-38-za-2025-r.pdf

Pozycje: wiersz „Inne przychody” 22/23; „Razem” 26/27, dochód 28 albo strata 29; 30 strata z lat ubiegłych;
31 podstawa (pełne zł); 32 stawka; 33 podatek (zł, gr); 34 podatek zagraniczny od sprzedaży = 0; 35 podatek
należny (pełne zł); 47, 48 dywidendy (zł, gr); 49 = 47 − 48 (pełne zł); 51 = 35 + 45 + 46 + 49 − 50;
72 liczba PIT/ZG. Zapłata kwoty z poz. 51 przed upływem terminu złożenia zeznania.

Niesprawdzone: nazwy ekranów w Twój e-PIT — karta ich nie podaje.

## Zmiany
- `tax/pit38.py`: `filing_guide()` (kroki: pozycja, nazwa, kwota, skąd) w `report["guide"]`;
  poz. 49 liczona jak na formularzu z 47 − 48; ostrzeżenie o pozycjach „za 2025 i 2026”.
- `templates/pit38.html`: karta (widoczna też w druku): przed wypełnieniem, kroki, czego nie wpisywać,
  po wysłaniu; dla lat po 2026 ostrzeżenie, że wzór trzeba sprawdzić.
- `tests/test_web_pit38.py`: pozycje i kwoty (zysk, strata), brak karty przed 2026, ostrzeżenie po 2026.
- README, CHANGELOG (przy wydaniu).

Poza zakresem: CSV, XLSX i dossier (mają już kwoty).
