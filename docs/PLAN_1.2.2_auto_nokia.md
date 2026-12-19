# Plan: Nokia Tracker bez 429. Profil `auto:nokia` we freellmapi + Nokia 1.2.2

## Kontekst
Nokia Tracker ocenia newsy przez freellmapi i ma przypięty model `gemini-3.1-flash-lite` (rpd_limit 20).
Ten sam model jest w profilach `text` i `public-text`. Inni klienci zużywają jego limit 20/20 codziennie
(15–18.12), więc zapytania Nokii (1–6 dziennie) dostają 429 `routing exhausted`, a newsy czekają nieocenione.
Przyczyna przypięcia: `seed_from_options` robi `INSERT OR IGNORE`, więc w bazie Nokii zostaje wartość z pierwszego startu.
Dodatkowo `/settings` oznacza każde `auto:*` jako „bez JSON schema”.

Ustalone na żywo w tej sesji:
- Routing freellmapi przy `response_format` pomija platformy, które go gubią (`router.js` ~2293). Gdy model
  odpowie prozą, przechodzi na następny (`proxy.js` ~3026/3239). Wyjątkiem jest tylko `fusion`.
  `/v1/models` po prostu nie ogłasza `supported_parameters` dla wpisów `auto:*` (`proxy.js` ~530).
- Budżet używa `json_schema` na `auto:text`. Działa to od pomiaru 2026-10-08 (`budget/suggest/client.py:4`).
- Klucze wszystkich dostawców `healthy`. Model 52 groq gpt-oss-120b: 7–11 udanych zapytań dziennie, 0 błędów, rpd 1000.

Decyzje usera: osobny profil (opcja 2), Z.ai na końcu łańcucha, poprawka kodu w wydaniu 1.2.2.

## E1. Profil `nokia` we freellmapi (admin API, bez edycji bazy)
Skrypt `~/docs/scripts/freellmapi-chain.py` (logowanie z `~/.config/freellmapi/admin.env`, wylogowanie w `finally`, nie wypisuje sekretów):
1. `python3 -I ~/docs/scripts/freellmapi-chain.py create nokia`, potem odczytać `id` nowego profilu (PID).
2. `PID=<id> … apply 52,60,613,366,156,59,167`
   (groq gpt-oss-120b → CF gpt-oss-120b → groq qwen3.8-27b → gemini-3.5-flash-lite → gemini-3.1-flash-lite
   → cohere command-a → zhipu glm-4.5-flash). Profil tworzony z `empty=True`, więc `auto_include_new_models=0`.
3. `PID=<id> … show` i sprawdzenie, że `auto:nokia` jest w `/v1/models`.
4. Test: jedno wywołanie `chat/completions` z `model=auto:nokia` i `SCORE_NEWS_SCHEMA`-podobnym `json_schema`,
   przez `secret-run freellmapi -- python3 -I <skrypt w scratchpadzie>`. Skrypt wypisuje tylko status, `model` z odpowiedzi
   i czy JSON się parsuje.
- Rollback: `DELETE /api/profiles/<id>`. Profil `nokia` jest nowy i nikt inny go nie używa. Restartu kontenera nie potrzeba.

## E2. Nokia 1.2.2: `auto:<nazwa>` uznane za zgodne ze schema (repo `/config/addons/nokia_tracker`, `main`)
- `nokia_tracker/ai/openai_compat.py`: w `list_models` i `model_supports_json_schema` id zaczynające się od `auto:`
  (ale nie samo `auto` ani `fusion`) dają `supports_schema=True`. Docstring modułu, pkt 1, do poprawy:
  łańcuchy `auto:<nazwa>` zmierzone jako działające.
- `templates/settings.html`: bez zmian logiki, bo opis bierze `supports_schema`.
- `ai/status.py`: `local_model_supported` korzysta z `list_models`, więc dziedziczy poprawkę.
- Testy: `tests/test_openai_compat.py` (przypadek `auto:nokia` → True, `auto`/`fusion` → False), `tests/test_ai_status.py`.
- Notka w `README.md` / `CHANGELOG.md` i opis opcji w `config.yaml` (`local_llm_model`): opcja trafia do bazy tylko przy
  pierwszym starcie, a później model zmienia się na stronie Ustawienia.
- Bump `config.yaml` → `1.2.2`, CHANGELOG. Potem `simplify` → `code-review` → `release`.
- Pytest z `--basetemp=/dev/shm/...`, plik po pliku (notatka o RAM-dysku). Znany czerwony test `test_web_routing` (PDF) nie blokuje.

## E3. Przełączenie Nokii na `auto:nokia`
- `secret-run ha -- ha-addon nokia_tracker GET /settings --text`: odczyt kompletu pól formularza.
- `POST /settings` z kompletem pól i `local_llm_model=auto:nokia`.
- Ponowny odczyt `/settings`: wybrany `auto:nokia`, bez ostrzeżenia (po 1.2.2).

## Weryfikacja
- Najbliższy przebieg `score_news` (co 30 min). W logu add-onu (`haiku-scout`, `ha_get_logs`) brak `HTTP 429`, a zaległe newsy ocenione.
- Tabela `requests` freellmapi (kopia `docker cp`, `mode=ro`): wpisy z `client_user_agent` `ha-nokia/1.2.2`, `requested_model=auto:nokia`,
  `status=success`, model z łańcucha.
- Strona `/settings` Nokii: `auto:nokia` bez etykiety „nie wybieraj”.

## Po zakończeniu
- Pamięć: dopisać do `project_llm_capacity_roadmap` (profil `nokia`, id, łańcuch, rollback). Plan skopiować do
  `/config/addons/nokia_tracker/docs/PLAN_1.2.2_auto_nokia.md` jako pierwszy krok.
