"""Trasy /pit38 (+eksporty CSV/XLSX) i /pit38/kreator. Wydzielone z
`test_web.py` (E3 — docs/ROADMAP_V3.md); fixture `client`/`seed` w conftest.py.

Etap 3+4 (docs/PLAN_0_28_0_ui_porzadki.md): `POST /lots`/`POST /lots/sell`
usunięte (zasiew przez `seed`), karta „Co jeśli sprzedam teraz" usunięta z
/pit38 (dublowała /wyplata gorszą matematyką) — testy `whatif_*` skasowane."""
import csv
import io
import re
from datetime import datetime

import openpyxl
import pytest

from nokia_tracker import db as dbm
from nokia_tracker.web import create_app


# --- PIT-38 (krok 15) ---

@pytest.fixture
def _fake_nbp_rate_pit38(monkeypatch):
    monkeypatch.setattr(
        "nokia_tracker.tax.lots.fx_nbp.rate_for_event",
        lambda conn, event_date: (4.0, "stub"))
    monkeypatch.setattr(
        "nokia_tracker.tax.dividends.fx_nbp.rate_for_event",
        lambda conn, event_date: (4.0, "stub"))
    monkeypatch.setattr(
        "nokia_tracker.tax.whatif.fx_nbp.rate_for_event",
        lambda conn, event_date: (4.0, "stub"))


def test_pit38_page_empty_state_shows_disclaimer(client):
    resp = client.get("/pit38")
    html = resp.get_data(as_text=True)
    assert "kalkulator pomocniczy" in html


def test_pit38_page_shows_policy_override_note_when_reported_value_set(
        client, seed, _fake_nbp_rate_pit38):
    seed.lot("2024-01-10", 10, 5.0)
    seed.sale("2024-06-01", 10, 8.0)
    client.post("/sales/1/report", data={
        "reported_revenue_pln": "999.0", "reported_cost_pln": "111.0"})

    html = client.get("/pit38?year=2024").get_data(as_text=True)

    assert "Zgłoszoną wartość" in html


def test_pit38_page_shows_three_policies_and_section_g(client, seed, _fake_nbp_rate_pit38):
    seed.lot("2024-01-10", 10, 5.0)
    seed.sale("2024-06-01", 10, 8.0)

    resp = client.get("/pit38?year=2024")
    html = resp.get_data(as_text=True)
    assert "Tylko własne" in html
    assert "Własne + dywidenda" in html
    assert "Wszystkie w wartości nabycia" in html
    assert "Sekcja G" in html
    assert "PIT/ZG" in html


def test_pit38_page_year_selector_filters_sale_trace(client, seed, _fake_nbp_rate_pit38):
    seed.lot("2023-01-10", 5, 5.0)
    seed.sale("2023-06-01", 5, 8.0)

    resp_2023 = client.get("/pit38?year=2023")
    resp_2024 = client.get("/pit38?year=2024")
    assert "2023-01-10" in resp_2023.get_data(as_text=True)
    assert "2023-01-10" not in resp_2024.get_data(as_text=True)


def test_pit38_year_selector_lists_years_with_data(client, seed, _fake_nbp_rate_pit38):
    # Krok 16 (§8.3): selektor to lista lat z rzeczywistymi zdarzeniami, nie
    # gołe pole liczbowe — 2023 (sprzedaż) i bieżący rok muszą się pojawić.
    seed.lot("2023-01-10", 5, 5.0)
    seed.sale("2023-06-01", 5, 8.0)

    html = client.get("/pit38").get_data(as_text=True)
    assert '<option value="2023"' in html
    assert f'<option value="{datetime.now().year}"' in html


def test_pit38_shows_total_due(client, seed, _fake_nbp_rate_pit38):
    # Krok 17: karta "Do wpisania w deklarację" pokazuje RAZEM DO ZAPŁATY =
    # podatek poz. C (wg aktywnej polityki) + dopłata sekcji G. Bez dywidend
    # w tym roku sekcja G = 0, więc razem = sam podatek poz. C: revenue
    # 10*8*4=320 - koszt 10*5*4=200 = 120 dochodu * 19% = 22.80.
    seed.lot("2024-01-10", 10, 5.0)
    seed.sale("2024-06-01", 10, 8.0)

    resp = client.get("/pit38?year=2024")
    html = resp.get_data(as_text=True)
    assert "RAZEM DO ZAPŁATY" in html
    assert "22.80" in html or "22,80" in html


def test_pit38_page_links_to_wyplata_instead_of_whatif(client):
    html = client.get("/pit38").get_data(as_text=True)
    assert "whatif_qty" not in html
    assert 'href="/wyplata"' in html


def test_pit38_print_mode_marks_page_for_print(client):
    resp = client.get("/pit38?print=1")
    html = resp.get_data(as_text=True)
    assert "print-mode" in html


def test_pit38_export_csv_returns_csv_attachment(client, seed, _fake_nbp_rate_pit38):
    seed.lot("2024-01-10", 10, 5.0)

    resp = client.get("/pit38/export.csv?year=2024")
    assert resp.status_code == 200
    assert resp.mimetype == "text/csv"
    assert "attachment" in resp.headers["Content-Disposition"]
    assert "pit38_2024.csv" in resp.headers["Content-Disposition"]


def test_pit38_export_xlsx_returns_xlsx_attachment(client, seed, _fake_nbp_rate_pit38):
    seed.lot("2024-01-10", 10, 5.0)

    resp = client.get("/pit38/export.xlsx?year=2024")
    assert resp.status_code == 200
    assert resp.mimetype == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    assert "pit38_2024.xlsx" in resp.headers["Content-Disposition"]
    # niepusty realny plik XLSX (magic bytes ZIP - openpyxl zapisuje jako zip)
    assert resp.data[:2] == b"PK"


# --- /pit38/kreator (krok 27, docs/PLAN_KROK_27_straty_kreator.md) ---

def _make_wizard_app(tmp_path, monkeypatch, filename="krok27_wizard.db"):
    """2023: strata (kupno 10 szt. po 10 EUR, sprzedaż po 5 EUR -> strata 200 PLN
    przy stałym kursie 4.0). 2024: dochód (kupno 10 szt. po 5 EUR, sprzedaż po
    8 EUR -> dochód 120 PLN, podatek 22.80 PLN bez odliczenia straty). Wywołuje
    `losses.rebuild()` od razu, żeby `tax_loss_carryforward` było zasilone
    niezależnie od tego, czy test w ogóle odwiedza /pit38/kreator (który sam
    robi rebuild) — patrz `tax/losses.py::rebuild`."""
    from nokia_tracker.tax import losses as lossesm
    from nokia_tracker.tax import lots as taxlots

    monkeypatch.setattr(
        "nokia_tracker.tax.lots.fx_nbp.rate_for_event", lambda conn, d: (4.0, "stub"))

    db_path = str(tmp_path / filename)
    conn = dbm.get_conn(db_path)
    dbm.migrate(conn)

    taxlots.add_lot(conn, "2023-01-10", "own", 10, 10.0)
    taxlots.record_sale(conn, "2023-06-01", 10, 5.0)
    taxlots.add_lot(conn, "2024-01-10", "own", 10, 5.0)
    taxlots.record_sale(conn, "2024-06-01", 10, 8.0)
    conn.commit()

    cfg = {"cost_basis_policy": "own_only", "pl_capital_gains_tax_pct": 19.0}
    lossesm.rebuild(conn, cfg)
    conn.close()
    return create_app(db_path), db_path


def test_pit38_wizard_checklist_shows_missing_import(client):
    html = client.get("/pit38/kreator").get_data(as_text=True)
    assert "Wgraj wyciąg za ten rok" in html
    assert "Brak zaimportowanego wyciągu z datą &#39;as of&#39; w tym roku." in html \
        or "Brak zaimportowanego wyciągu z datą 'as of' w tym roku." in html


def test_pit38_wizard_page_lists_deduction_form_for_available_loss(tmp_path, monkeypatch):
    app, _db_path = _make_wizard_app(tmp_path, monkeypatch)
    with app.test_client() as c:
        html = c.get("/pit38/kreator?year=2024").get_data(as_text=True)
        assert "Strata z 2023" in html
        assert "Zapisz odliczenie" in html


def test_pit38_wizard_deduct_valid_amount_reduces_total_due(tmp_path, monkeypatch):
    app, _db_path = _make_wizard_app(tmp_path, monkeypatch)
    with app.test_client() as c:
        before = c.get("/pit38?year=2024").get_data(as_text=True)
        assert "22.80" in before or "22,80" in before

        wizard_html = c.get("/pit38/kreator?year=2024").get_data(as_text=True)
        loss_id = re.search(r'name="loss_id" value="(\d+)"', wizard_html).group(1)

        resp = c.post(
            "/pit38/kreator/odlicz",
            data={"year": "2024", "loss_id": loss_id, "amount_pln": "50"},
            follow_redirects=False)
        assert resp.status_code == 302
        assert "deduct_error" not in resp.headers["Location"]

        # dochód po odliczeniu: 120 - 50 = 70 * 19% = 13.30
        after = c.get("/pit38?year=2024").get_data(as_text=True)
        assert "13.30" in after or "13,30" in after


def test_pit38_wizard_deduct_over_limit_redirects_with_error_and_no_write(tmp_path, monkeypatch):
    app, db_path = _make_wizard_app(tmp_path, monkeypatch)
    with app.test_client() as c:
        wizard_html = c.get("/pit38/kreator?year=2024").get_data(as_text=True)
        loss_id = re.search(r'name="loss_id" value="(\d+)"', wizard_html).group(1)

        conn = dbm.get_conn(db_path)
        before_count = conn.execute("SELECT COUNT(*) FROM tax_loss_deductions").fetchone()[0]
        conn.close()

        resp = c.post(
            "/pit38/kreator/odlicz",
            data={"year": "2024", "loss_id": loss_id, "amount_pln": "99999"},
            follow_redirects=False)
        assert resp.status_code == 302
        assert "deduct_error" in resp.headers["Location"]

        conn = dbm.get_conn(db_path)
        after_count = conn.execute("SELECT COUNT(*) FROM tax_loss_deductions").fetchone()[0]
        conn.close()
        assert after_count == before_count == 0


def test_pit38_wizard_close_blocked_by_unresolved_balance_conflict(tmp_path, monkeypatch):
    app, db_path = _make_wizard_app(tmp_path, monkeypatch)
    conn = dbm.get_conn(db_path)
    conn.execute(
        "INSERT INTO imports (filename, file_sha256, as_of_date) VALUES ('x','y','2024-12-31')")
    import_id = conn.execute("SELECT id FROM imports").fetchone()[0]
    conn.execute(
        "INSERT INTO import_conflicts (import_id, entity_type, natural_key, existing_json, "
        "incoming_json, resolved) VALUES (?, 'balance', 'k', '{}', '{}', 0)", (import_id,))
    conn.commit()
    conn.close()

    with app.test_client() as c:
        resp = c.post("/pit38/kreator/zamknij", data={"year": "2024"}, follow_redirects=False)
        assert resp.status_code == 302
        assert "close_error=1" in resp.headers["Location"]

    conn = dbm.get_conn(db_path)
    assert conn.execute(
        "SELECT COUNT(*) FROM tax_year_closed WHERE year=2024").fetchone()[0] == 0
    conn.close()


def test_pit38_wizard_close_succeeds_and_writes_snapshot_when_steps_done(tmp_path, monkeypatch):
    app, db_path = _make_wizard_app(tmp_path, monkeypatch)
    conn = dbm.get_conn(db_path)
    conn.execute(
        "INSERT INTO imports (filename, file_sha256, as_of_date) VALUES ('x','y','2024-12-31')")
    conn.commit()
    conn.close()

    with app.test_client() as c:
        resp = c.post("/pit38/kreator/zamknij", data={"year": "2024"}, follow_redirects=False)
        assert resp.status_code == 302
        assert "closed=1" in resp.headers["Location"]

    conn = dbm.get_conn(db_path)
    row = conn.execute("SELECT * FROM tax_year_closed WHERE year=2024").fetchone()
    conn.close()
    assert row is not None
    assert row["total_due_pln_snapshot"] == pytest.approx(22.80)


def test_pit38_wizard_reopen_clears_tax_year_closed(tmp_path, monkeypatch):
    app, db_path = _make_wizard_app(tmp_path, monkeypatch)
    conn = dbm.get_conn(db_path)
    conn.execute(
        "INSERT INTO imports (filename, file_sha256, as_of_date) VALUES ('x','y','2024-12-31')")
    conn.commit()
    conn.close()

    with app.test_client() as c:
        c.post("/pit38/kreator/zamknij", data={"year": "2024"})
        resp = c.post("/pit38/kreator/odblokuj", data={"year": "2024"}, follow_redirects=False)
        assert resp.status_code == 302

    conn = dbm.get_conn(db_path)
    assert conn.execute(
        "SELECT COUNT(*) FROM tax_year_closed WHERE year=2024").fetchone()[0] == 0
    conn.close()


def test_pit38_page_shows_available_loss_card_and_wizard_link(tmp_path, monkeypatch):
    app, _db_path = _make_wizard_app(tmp_path, monkeypatch)
    with app.test_client() as c:
        html = c.get("/pit38?year=2024").get_data(as_text=True)
        assert "Straty z lat ubiegłych" in html
        assert "200.00" in html  # total_remaining_pln
        assert 'href="/pit38/kreator?year=2024"' in html


def test_pit38_page_shows_no_loss_message_when_none_available(client):
    html = client.get("/pit38").get_data(as_text=True)
    assert "Brak dostępnych strat" in html
    assert "/pit38/kreator" not in html


# --- krok 18: /pit38 Sekcja G schowana, gdy brak dywidend ---

def test_pit38_section_g_hidden_when_no_dividends(client):
    html = client.get("/pit38").get_data(as_text=True)
    assert "Brak dywidend w" in html


def test_pit38_2026_shows_filing_amounts_in_page_and_exports(
        client, seed, _fake_nbp_rate_pit38):
    seed.lot("2026-01-10", 10, 5.0)
    seed.sale("2026-06-01", 10, 8.0)

    page = client.get("/pit38?year=2026").get_data(as_text=True)
    csv_text = client.get("/pit38/export.csv?year=2026").get_data(as_text=True)
    dossier = client.get("/pit38/dokumentacja.html?year=2026").get_data(as_text=True)
    workbook = openpyxl.load_workbook(
        io.BytesIO(client.get("/pit38/export.xlsx?year=2026").data))
    cells = [c for row in workbook["Podsumowanie"].values for c in row]

    assert "pełne złote" in page
    assert "Do wpisania w deklaracji" in csv_text
    assert "Do wpisania w deklaracji" in cells
    for text in (page, dossier, csv_text, " ".join(str(c) for c in cells)):
        assert "PIT/ZG: niewymagany" in text
        assert "poz. 34" in text


def test_pit38_before_2026_has_no_filing_block(client, seed, _fake_nbp_rate_pit38):
    seed.lot("2024-01-10", 10, 5.0)
    seed.sale("2024-06-01", 10, 8.0)

    page = client.get("/pit38?year=2024").get_data(as_text=True)
    csv_text = client.get("/pit38/export.csv?year=2024").get_data(as_text=True)

    assert "pełne złote" not in page
    assert "Do wpisania w deklaracji" not in csv_text


# --- E4: karta „Jak wypełnić PIT-38” (lata od 2026) ---

def _guide_amounts(db_path, year):
    from nokia_tracker import settings as settingsm
    from nokia_tracker.tax import pit38 as taxpit38

    conn = dbm.get_conn(db_path)
    report = taxpit38.annual_report(conn, settingsm.get_settings(conn), year)
    conn.close()
    return {step["pos"]: step["amount"] for step in report["guide"] or []}


def test_pit38_guide_lists_positions_for_gain(client, db_path, seed, _fake_nbp_rate_pit38):
    # przychód 10*8*4=320, koszt 10*5*4=200, dochód 120, podatek 22.80 -> 23
    seed.lot("2026-01-10", 10, 5.0)
    seed.sale("2026-06-01", 10, 8.0)

    amounts = _guide_amounts(db_path, 2026)

    assert amounts == {
        "22": "320.00", "23": "200.00", "26": "320.00", "27": "200.00",
        "28": "120.00", "31": "120", "32": "19%", "33": "22.80",
        "34": "0", "35": "23", "51": "23"}
    html = client.get("/pit38?year=2026").get_data(as_text=True)
    assert "Jak wypełnić PIT-38" in html
    assert "przed upływem terminu" in html
    assert "sprawdź wzór" not in html


def test_pit38_guide_shows_loss_in_position_29(db_path, seed, _fake_nbp_rate_pit38):
    seed.lot("2026-01-10", 10, 8.0)
    seed.sale("2026-06-01", 10, 5.0)

    amounts = _guide_amounts(db_path, 2026)

    assert amounts["29"] == "120.00"
    assert "28" not in amounts
    assert amounts["31"] == "0"


def test_pit38_guide_dividend_positions(db_path, seed, _fake_nbp_rate_pit38):
    # brutto 100 EUR * 4 = 400 PLN; 19% = 76, zaliczenie 15% = 60, poz. 49 = 16
    seed.dividend("2026-05-01", 100.0, withholding_pct=35.0)
    seed.conn.commit()

    amounts = _guide_amounts(db_path, 2026)

    assert amounts == {"47": "76.00", "48": "60.00", "49": "16", "51": "16"}


def test_pit38_guide_absent_before_2026(client, db_path, seed, _fake_nbp_rate_pit38):
    seed.lot("2025-01-10", 10, 5.0)
    seed.sale("2025-06-01", 10, 8.0)

    assert _guide_amounts(db_path, 2025) == {}
    assert "Jak wypełnić PIT-38" not in client.get("/pit38?year=2025").get_data(as_text=True)


def test_pit38_guide_warns_to_check_form_after_2026(client, seed, _fake_nbp_rate_pit38):
    seed.lot("2027-01-10", 10, 5.0)
    seed.sale("2027-06-01", 10, 8.0)

    assert "sprawdź wzór" in client.get("/pit38?year=2027").get_data(as_text=True)


# --- E4, poprawki z review: suma = poz. 51 i ostrzeżenia przy niepewnych kwotach ---

def _report(db_path, year):
    from nokia_tracker import settings as settingsm
    from nokia_tracker.tax import pit38 as taxpit38

    conn = dbm.get_conn(db_path)
    report = taxpit38.annual_report(conn, settingsm.get_settings(conn), year)
    conn.close()
    return report


def _deduct_2025_loss(seed, amount_pln):
    """Strata 2025 = 200 zł, sprzedaż 2026 z dochodem 120 zł i odliczenie."""
    from nokia_tracker import settings as settingsm
    from nokia_tracker.tax import losses as lossesm

    seed.lot("2025-01-10", 10, 10.0)
    seed.sale("2025-06-01", 10, 5.0)
    seed.lot("2026-01-10", 10, 5.0)
    seed.sale("2026-06-01", 10, 8.0)
    cfg = settingsm.get_settings(seed.conn)
    lossesm.rebuild(seed.conn, cfg)
    loss_id = seed.conn.execute(
        "SELECT id FROM tax_loss_carryforward WHERE cost_basis_policy=?",
        (cfg["cost_basis_policy"],)).fetchone()[0]
    lossesm.record_deduction(seed.conn, cfg, loss_id, 2026, amount_pln)
    seed.conn.commit()


def test_pit38_2026_total_due_equals_position_51(db_path, seed, _fake_nbp_rate_pit38):
    from nokia_tracker import cash as cashm
    from nokia_tracker import settings as settingsm

    seed.lot("2026-01-10", 10, 5.0)
    seed.sale("2026-06-01", 10, 8.0)

    assert _report(db_path, 2026)["total_due_pln"] == 23
    conn = dbm.get_conn(db_path)
    summary = cashm.tax_liability(conn, settingsm.get_settings(conn), 2026)
    conn.close()
    assert summary["due_pln"] == summary["due_from_sales_pln"] == 23


def test_pit38_2026_deducted_loss_in_position_30(db_path, seed, _fake_nbp_rate_pit38):
    _deduct_2025_loss(seed, 50.0)

    report = _report(db_path, 2026)
    amounts = {step["pos"]: step["amount"] for step in report["guide"]}

    assert (amounts["30"], amounts["31"], amounts["51"]) == ("50.00", "70", "13")
    assert report["filing"]["warnings_pl"] == []


def test_pit38_2026_warns_when_deducted_loss_exceeds_income(
        client, seed, _fake_nbp_rate_pit38):
    _deduct_2025_loss(seed, 100.0)
    seed.conn.execute(
        "UPDATE sales SET reported_revenue_pln=320, reported_cost_pln=280 "
        "WHERE sale_date LIKE '2026%'")
    seed.conn.commit()

    html = client.get("/pit38?year=2026").get_data(as_text=True)

    assert "przekracza dochód" in html


def test_pit38_2026_warns_about_partially_reported_sale(
        client, seed, _fake_nbp_rate_pit38):
    seed.lot("2026-01-10", 10, 5.0)
    seed.sale("2026-06-01", 10, 8.0)
    seed.conn.execute("UPDATE sales SET reported_cost_pln=100")
    seed.conn.commit()

    assert "tylko przychód albo tylko koszt" in client.get(
        "/pit38?year=2026").get_data(as_text=True)


def test_pit38_2026_warns_about_dividend_without_nbp_rate(
        client, seed, _fake_nbp_rate_pit38):
    seed.dividend("2026-05-01", 100.0)
    seed.conn.execute("UPDATE dividends SET gross_pln=NULL")
    seed.conn.commit()

    for url in ("/pit38?year=2026", "/pit38/export.csv?year=2026",
                "/pit38/dokumentacja.html?year=2026"):
        assert "bez kursu NBP" in client.get(url).get_data(as_text=True), url


def test_pit38_after_2026_export_warns_about_unchecked_form(client):
    csv_text = client.get("/pit38/export.csv?year=2027").get_data(as_text=True)

    assert "sprawdź wzór" in csv_text


# --- jedno źródło pozycji: karta, dossier i eksporty pokazują to samo ---

def _card_html(page):
    """Pierwsza karta strony — „Do wpisania w deklarację”."""
    start = page.index("Do wpisania w deklarację")
    return page[start:page.index('<div class="card', start)]


def test_pit38_card_before_2026_keeps_labels(client, seed, _fake_nbp_rate_pit38):
    seed.lot("2025-01-10", 10, 5.0)
    seed.sale("2025-06-01", 10, 8.0)

    card = _card_html(client.get("/pit38?year=2025").get_data(as_text=True))

    assert re.findall(r'class="stat-label">([^<]*)<', card) == [
        "Poz. C — przychód", "Poz. C — koszt", "Poz. C — dochód",
        "Poz. C — podatek", "Sekcja G — dopłata w PL", "RAZEM DO ZAPŁATY"]
    assert "Poz. C — podatek" in client.get(
        "/pit38/dokumentacja.html?year=2025").get_data(as_text=True)


def test_pit38_2026_page_and_dossier_drop_grosze_row(client, seed, _fake_nbp_rate_pit38):
    seed.lot("2026-01-10", 10, 5.0)
    seed.sale("2026-06-01", 10, 8.0)

    for url in ("/pit38?year=2026", "/pit38/dokumentacja.html?year=2026"):
        html = client.get(url).get_data(as_text=True)
        assert "Poz. C — podatek" not in html, url
        assert "RAZEM DO ZAPŁATY" not in html, url
        assert "Kwoty do wpisania" not in html, url
    card = _card_html(client.get("/pit38?year=2026").get_data(as_text=True))
    assert "poz. 51 = poz. 35 + poz. 49" in card.lower()


def test_pit38_2026_same_positions_in_card_dossier_and_exports(
        client, seed, _fake_nbp_rate_pit38):
    seed.lot("2026-01-10", 10, 5.0)
    seed.sale("2026-06-01", 10, 8.0)
    seed.dividend("2026-05-01", 100.0, withholding_pct=35.0)
    seed.conn.commit()
    expected = {
        "22": "320.00", "23": "200.00", "26": "320.00", "27": "200.00",
        "28": "120.00", "31": "120", "32": "19%", "33": "22.80", "34": "0",
        "35": "23", "47": "76.00", "48": "60.00", "49": "16", "51": "39"}

    def number(value):
        text = str(value)
        return text if text.endswith("%") else float(text)

    expected_numbers = {pos: number(v) for pos, v in expected.items()}

    card = _card_html(client.get("/pit38?year=2026").get_data(as_text=True))
    card_pairs = dict(re.findall(
        r'\(poz\. (\d+)\)</span>\s*<span class="stat-value">([^<]*)<span', card))
    assert card_pairs == {
        pos: expected[pos] for pos in ("31", "34", "35", "47", "48", "49", "51")}

    dossier = client.get("/pit38/dokumentacja.html?year=2026").get_data(as_text=True)
    dossier_pairs = dict(re.findall(
        r'<td>(\d+)</td>\s*<td>[^<]*</td>\s*<td class="num">([^<]*)</td>', dossier))
    assert dossier_pairs == expected

    csv_rows = csv.reader(io.StringIO(
        client.get("/pit38/export.csv?year=2026").get_data(as_text=True)))
    workbook = openpyxl.load_workbook(
        io.BytesIO(client.get("/pit38/export.xlsx?year=2026").data))
    for rows in (csv_rows, workbook["Podsumowanie"].values):
        pairs = {}
        for row in rows:
            match = re.match(r"Poz\. (\d+) - ", str(row[0])) if row else None
            if match:
                assert row[0].isascii()
                pairs[match.group(1)] = number(row[1])
        assert pairs == expected_numbers
