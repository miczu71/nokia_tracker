"""Trzy polityki kosztu liczone równolegle na tym samym zbiorze alokacji
(BLUEPRINT §3a). Żadna z nich nie jest "poprawniejsza" niż inne — różnią
się tym, które loty (poza `own`) uznają za mające koszt nabycia, więc
dają trzy różne, prawnie uzasadnione kwoty podatku. Decyzję, którą
zastosować w PIT-38, użytkownik podejmuje świadomie, widząc wszystkie
trzy obok siebie z podstawą prawną — nie przez domyślne ustawienie
`cost_basis_policy`, które tylko wskazuje, która jest "aktywna" do
porównania (`delta_vs_active_pln`).

`sale_allocations.cost_pln` to zawsze surowy koszt nabycia zapisany przez
`tax/lots.py` — filtr polityki nakłada się dopiero tutaj, przy odczycie.
"""
from __future__ import annotations

import sqlite3
from ..settings import DEFAULT_COST_BASIS_POLICY

POLICIES: dict[str, set[str]] = {
    "own_only": {"own"},
    "own_plus_drip": {"own", "dividend_drip"},
    "all_at_acquisition": {"own", "matched", "lti", "dividend_drip"},
}

LEGAL_BASIS_PL: dict[str, str] = {
    "own_only": (
        "Za pozostałe akcje nic nie zapłaciłeś, a ich opodatkowanie odroczono "
        "do zbycia (art. 24 ust. 11-12a ustawy o PIT) — nie ma czego odliczyć. "
        "Najwyższy podatek, najmniejsze ryzyko sporu."
    ),
    "own_plus_drip": (
        "DRIP kupujesz za pieniądze już opodatkowane jako dywidenda — "
        "koszt realnie poniesiony."
    ),
    "all_at_acquisition": (
        "Dopuszczalne TYLKO jeśli wartość dokładki i LTI była wykazana jako "
        "przychód ze stosunku pracy (PIT-11) — w przeciwnym razie to podwójne "
        "odliczenie."
    ),
}


def compute_all_policies(conn: sqlite3.Connection, cfg: dict, year: int | None = None) -> dict:
    """Zwraca `{polityka: {revenue_pln, cost_pln, income_pln, tax_pln,
    legal_basis_pl, delta_vs_active_pln}}` dla wszystkich trzech polityk
    naraz, policzone z tych samych zapisanych alokacji sprzedaży.

    `year`: rok podatkowy (kalendarzowy, wg `sales.sale_date`). `None`
    (domyślnie, gdy też `cfg['tax_year']` nie jest ustawione) = wszystkie
    lata łącznie.

    Krok 20: sprzedaż z ustawionym `reported_revenue_pln`/`reported_cost_pln`
    (np. zgodnie z ręcznym arkuszem użytkownika, gdy deklaracja już złożona i
    świadomie NIE jest korygowana — patrz docs/PLAN_KROK_20_reported_override.md)
    wnosi do agregatu te nadpisane liczby zamiast sumy z `sale_allocations`.
    `sale_allocations`/`lots` NIE są przy tym dotykane — realny ślad FIFO
    zostaje niezmieniony i nadal widoczny per lot, tylko agregat PIT-38 się
    różni. Ponieważ arkusz nie ma trzech wariantów kosztu jak silnik, taka
    sprzedaż wnosi tę SAMĄ kwotę kosztu do wszystkich trzech polityk."""
    if year is None:
        year = cfg.get("tax_year") or None

    sales_query = "SELECT id, reported_revenue_pln, reported_cost_pln FROM sales"
    params: tuple = ()
    if year:
        sales_query += " WHERE strftime('%Y', sale_date) = ?"
        params = (str(year),)
    sale_rows = conn.execute(sales_query, params).fetchall()

    alloc_rows = conn.execute(
        "SELECT sa.sale_id, sa.cost_pln, sa.revenue_pln, l.lot_type "
        "FROM sale_allocations sa JOIN lots l ON l.id = sa.lot_id").fetchall()
    allocs_by_sale: dict[int, list] = {}
    for r in alloc_rows:
        allocs_by_sale.setdefault(r["sale_id"], []).append(r)

    # Przychód nie zależy od polityki kosztu — to ta sama sprzedaż,
    # różni się tylko to, ile kosztu wolno od niej odjąć.
    total_revenue_pln = 0.0
    for sale in sale_rows:
        if sale["reported_revenue_pln"] is not None:
            total_revenue_pln += sale["reported_revenue_pln"]
        else:
            total_revenue_pln += sum(
                a["revenue_pln"] for a in allocs_by_sale.get(sale["id"], []))
    tax_rate = cfg.get("pl_capital_gains_tax_pct", 19.0) / 100

    result: dict[str, dict] = {}
    for name, allowed_types in POLICIES.items():
        cost_pln = 0.0
        for sale in sale_rows:
            if sale["reported_cost_pln"] is not None:
                cost_pln += sale["reported_cost_pln"]
            else:
                cost_pln += sum(
                    a["cost_pln"] for a in allocs_by_sale.get(sale["id"], [])
                    if a["lot_type"] in allowed_types)
        income_pln = total_revenue_pln - cost_pln
        # Strata z akcji nie obniża podatku (nie miesza się ze strumieniem
        # dywidendowym - BLUEPRINT §3a, PIT-38 sekcja G) - podatek 0, nigdy ujemny.
        tax_pln = round(max(0.0, income_pln * tax_rate), 2)
        result[name] = {
            "revenue_pln": round(total_revenue_pln, 2),
            "cost_pln": round(cost_pln, 2),
            "income_pln": round(income_pln, 2),
            "tax_pln": tax_pln,
            "legal_basis_pl": LEGAL_BASIS_PL[name],
        }

    active_policy = cfg.get("cost_basis_policy", DEFAULT_COST_BASIS_POLICY)
    active_tax_pln = result[active_policy]["tax_pln"]
    for data in result.values():
        data["delta_vs_active_pln"] = round(data["tax_pln"] - active_tax_pln, 2)

    return result


def reported_override_summary(conn: sqlite3.Connection, cfg: dict,
                               year: int | None = None) -> dict:
    """Etap 2 (docs/PLAN_0_28_0_ui_porzadki.md): wyjaśnienie, DLACZEGO trzy
    polityki kosztu bywają identyczne — gdy każda sprzedaż w zakresie ma
    ręcznie ustawione `reported_cost_pln` (krok 20, "Zgłoszona wartość" na
    /sales), `compute_all_policies()` wnosi tę SAMĄ kwotę kosztu do
    wszystkich trzech polityk (linie 90-95 wyżej) — arkusz użytkownika nie ma
    trzech wariantów, więc silnik nie zgaduje. Ten sam filtr roku co
    `compute_all_policies()`, zero nowej matematyki — tylko odczyt, ile
    sprzedaży ma nadpisanie."""
    if year is None:
        year = cfg.get("tax_year") or None

    query = "SELECT sale_date, reported_cost_pln FROM sales"
    params: tuple = ()
    if year:
        query += " WHERE strftime('%Y', sale_date) = ?"
        params = (str(year),)
    rows = conn.execute(query, params).fetchall()

    total = len(rows)
    overridden_rows = [r for r in rows if r["reported_cost_pln"] is not None]
    overridden = len(overridden_rows)
    return {
        "total": total,
        "overridden": overridden,
        "flattens_comparison": overridden > 0 and overridden == total,
        "sale_dates": [r["sale_date"] for r in overridden_rows],
    }
