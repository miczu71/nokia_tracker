"""Eksport PIT-38 do CSV/XLSX (`exports/pit38.py`) zgodny z `annual_report`.

Zero HTTP: `to_csv`/`to_xlsx` wołane wprost na raporcie z silnika. Dane
syntetyczne (repo PUBLIC): lot 10 szt. @5 EUR, sprzedaż 10 szt. @8 EUR,
dywidenda 100 EUR brutto przy 35% u źródła, kurs NBP stub 4.0 PLN/EUR."""
from __future__ import annotations

import csv
import io

import openpyxl
import pytest

from nokia_tracker import settings as settingsm
from nokia_tracker.exports import pit38 as export_pit38
from nokia_tracker.tax import pit38 as taxpit38


@pytest.fixture(autouse=True)
def _fake_nbp_rate(monkeypatch):
    monkeypatch.setattr(
        "nokia_tracker.tax.lots.fx_nbp.rate_for_event",
        lambda conn, event_date: (4.0, "stub"))
    monkeypatch.setattr(
        "nokia_tracker.tax.dividends.fx_nbp.rate_for_event",
        lambda conn, event_date: (4.0, "stub"))


def _seed_sale_and_dividend(seed, year):
    seed.lot(f"{year}-01-10", 10, 5.0)
    seed.sale(f"{year}-06-01", 10, 8.0)
    seed.dividend(f"{year}-05-01", 100.0, withholding_pct=35.0)
    seed.conn.commit()


def _report(seed, year):
    cfg = settingsm.get_settings(seed.conn)
    return taxpit38.annual_report(seed.conn, cfg, year)


def _export_trace(report):
    """Jak `web/routes_podatki.py::_enrich_trace_row_for_export` (zagnieżdżona
    funkcja w create_app, nieosiągalna z testu): kwoty EUR z PLN / kurs. Numery
    tabel NBP pomijamy (None) — testy ich nie sprawdzają."""
    rows = []
    for row in report["sale_trace"]:
        lot_rate, sale_rate = row["lot_nbp_rate"], row["sale_nbp_rate"]
        rows.append({
            **row,
            "cost_eur": row["cost_pln"] / lot_rate if lot_rate else None,
            "revenue_eur": row["revenue_pln"] / sale_rate if sale_rate else None,
            "lot_table_no": None,
            "sale_table_no": None,
        })
    return rows


def _csv_rows(report):
    text = export_pit38.to_csv(report["year"], report, _export_trace(report))
    return list(csv.reader(io.StringIO(text)))


def _xlsx_rows(report):
    data = export_pit38.to_xlsx(report["year"], report, _export_trace(report))
    workbook = openpyxl.load_workbook(io.BytesIO(data))
    return [list(row) for row in workbook["Podsumowanie"].iter_rows(values_only=True)]


def _same(cell, expected):
    """Tekst (kwota pct) — dokładnie; liczba — numerycznie (CSV zwraca tekst)."""
    if isinstance(expected, str):
        return cell == expected
    try:
        return float(cell) == pytest.approx(expected)
    except (TypeError, ValueError):
        return False


def _has_label_value_pair(rows, label, expected):
    """Czy JEDEN wiersz ma etykietę zawierającą `label` i wartość `expected` w 2. komórce."""
    return any(
        len(row) >= 2 and row[0] and label in str(row[0]) and _same(row[1], expected)
        for row in rows)


def _value_of(rows, label):
    """Druga komórka wiersza, którego pierwsza komórka równa się `label` dokładnie."""
    for row in rows:
        if len(row) >= 2 and row[0] == label:
            return row[1]
    raise AssertionError(f"brak wiersza o etykiecie {label!r}")


def _has_any_position_row(rows):
    return any(row and row[0] and "Poz. " in str(row[0]) for row in rows)


def test_2026_every_filing_position_is_in_csv_and_xlsx_same_row(seed):
    _seed_sale_and_dividend(seed, 2026)
    report = _report(seed, 2026)
    positions = report["filing"]["positions"]
    assert {p["pos"] for p in positions} >= {"22", "31", "32", "47", "48", "49", "51"}

    csv_rows = _csv_rows(report)
    xlsx_rows = _xlsx_rows(report)

    for item in positions:
        label = f"Poz. {item['pos']} "
        expected = item["amount"] if item["unit"] == "pct" else item["value"]
        assert _has_label_value_pair(csv_rows, label, expected), (
            f"CSV: brak wiersza {label!r} z wartością {expected!r}")
        assert _has_label_value_pair(xlsx_rows, label, expected), (
            f"XLSX: brak wiersza {label!r} z wartością {expected!r}")


def test_2026_csv_and_xlsx_labels_are_ascii(seed):
    _seed_sale_and_dividend(seed, 2026)
    report = _report(seed, 2026)

    labels = [str(row[0]) for row in _csv_rows(report) if row and row[0]]
    labels += [str(row[0]) for row in _xlsx_rows(report) if row and row[0]]
    for label in labels:
        if "Poz. " in label:
            assert label.isascii(), label


def test_2025_export_has_no_filing_positions(seed):
    _seed_sale_and_dividend(seed, 2025)
    report = _report(seed, 2025)
    assert report["filing"] is None

    assert not _has_any_position_row(_csv_rows(report))
    assert not _has_any_position_row(_xlsx_rows(report))


def test_2025_csv_has_pit_zg_and_section_g_rows(seed):
    _seed_sale_and_dividend(seed, 2025)
    report = _report(seed, 2025)
    rows = _csv_rows(report)
    pit_zg = report["pit_zg"]
    section_g = report["section_g"]

    assert ["PIT/ZG", "Kraj", pit_zg["country"]] in [r[:3] for r in rows]
    assert float(_value_of(rows, "Dochod zagraniczny PLN")) == pytest.approx(
        pit_zg["foreign_income_pln"])
    assert float(_value_of(rows, "Podatek zaplacony za granica PLN")) == pytest.approx(
        pit_zg["foreign_tax_paid_pln"])

    assert float(_value_of(rows, "Brutto PLN")) == pytest.approx(section_g["gross_pln"])
    assert float(_value_of(rows, "Pobrane u zrodla PLN")) == pytest.approx(
        section_g["withholding_paid_pln"])
    assert float(_value_of(rows, "Zaliczenie traktatowe PLN")) == pytest.approx(
        section_g["credit_pln"])
    assert float(_value_of(rows, "Belka PLN")) == pytest.approx(section_g["belka_pln"])
    assert float(_value_of(rows, "Doplata w PL PLN")) == pytest.approx(
        section_g["pl_tax_due_pln"])


def test_2025_xlsx_podsumowanie_has_pit_zg_rows(seed):
    _seed_sale_and_dividend(seed, 2025)
    report = _report(seed, 2025)
    rows = _xlsx_rows(report)

    assert ["PIT/ZG", "Kraj", report["pit_zg"]["country"]] in [r[:3] for r in rows]
    assert float(_value_of(rows, "Dochod zagraniczny PLN")) == pytest.approx(
        report["pit_zg"]["foreign_income_pln"])
