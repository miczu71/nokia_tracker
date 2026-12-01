"""Roczny raport PIT-38 ze śladem obliczeń (BLUEPRINT §3a, krok 15).

Jedna funkcja wejściowa, `annual_report()`, spina moduły zbudowane w
krokach 11-15 bez duplikowania ich logiki:
- poz. C (kapitały): `tax/policy.py::compute_all_policies()` — trzy polityki
  kosztu obok siebie, ta sama funkcja co na stronie `/lots`.
- sekcja G (dywidendy): `tax/dividends.py::compute_dividend_tax_pln()` — u
  źródła / zaliczenie traktatowe / Belka / dopłata w PL, na kursie NBP
  zamrożonym na Record Date, zsumowane per rok.
- PIT/ZG: do 2025 pochodna sekcji G; od 2026 nota „niewymagany”.
- ślad per lot: `sale_allocations` JOIN `sales`/`lots` — pokazuje DOKŁADNIE,
  który lot ile kosztował i po jakim kursie, żeby dało się zweryfikować
  liczbę, a nie przyjąć ją na wiarę (klauzula z BLUEPRINT §3a).

Rok filtruje sprzedaże po `sales.sale_date` i dywidendy po `dividends.pay_date`
(w tym schemacie `pay_date` to w istocie Record Date, patrz `add_dividend`) —
NIE po dacie nabycia lotu, bo lot mógł być kupiony w innym roku niż sprzedany.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal

from . import dividends as taxdiv
from . import losses as taxlosses
from . import policy as taxpolicy
from ..settings import DEFAULT_COST_BASIS_POLICY


def years_with_data(conn: sqlite3.Connection) -> list[int]:
    """Lata mające jakiekolwiek zdarzenie podatkowe (sprzedaż LUB dywidenda)
    — krok 16 (§8.3): selektor roku na `/pit38` ma pokazywać lata, w
    których jest co przeglądać, zamiast gołego pola liczbowego, w które
    łatwo wpisać rok bez żadnych danych i patrzeć na same zera. Bieżący
    rok jest zawsze w liście, nawet bez zdarzeń — użytkownik oczekuje go
    jako domyślnej opcji. Wyciągnięte z web.py w kroku 29 — ai/chat.py
    (rozpoznawanie roku z pytania) potrzebuje tej samej listy."""
    rows = conn.execute(
        "SELECT strftime('%Y', sale_date) AS y FROM sales "
        "UNION SELECT strftime('%Y', pay_date) AS y FROM dividends").fetchall()
    years = {int(r["y"]) for r in rows if r["y"]}
    years.add(datetime.now().year)
    return sorted(years, reverse=True)

# Od tego roku raport ma układ formularza (przychód brutto, prowizja w
# kosztach, kwoty do wpisania w pełnych złotych). Lata wcześniejsze są już
# rozliczone i ich liczby się nie zmieniają.
FORM_LAYOUT_FROM_YEAR = 2026


FOREIGN_TAX_WARNING_PL = (
    "Fińskiego podatku od dywidend nie wpisuj w poz. 34 (podatek od sprzedaży "
    "akcji) — należy wyłącznie do poz. 48. Numery pozycji wg wzoru PIT-38 (18) za 2025 i 2026."
)


def _pit_zg_not_required(income_pln: float) -> dict:
    """Art. 13 ust. 5 UPO PL–FI: zysk ze sprzedaży akcji opodatkowuje tylko
    Polska, więc nie ma podatku zagranicznego do odliczenia; dywidendy
    (art. 30a) idą wyłącznie do części G PIT-38."""
    income_pln = max(0.0, income_pln)
    return {
        "required": False,
        "country": "Finlandia",
        "foreign_income_pln": income_pln,
        "foreign_tax_paid_pln": 0.0,
        "note_pl": (
            "PIT/ZG: niewymagany (art. 13 ust. 5 umowy Polska–Finlandia; "
            "dywidendy tylko w części G PIT-38). Potwierdź na wzorze za dany rok. "
            "Jeśli formularz go wymusza: Finlandia, dochód ze sprzedaży "
            f"{income_pln:.2f} PLN, podatek zapłacony za granicą 0."
        ),
    }


def whole_zloty(value: float) -> int:
    """Art. 63 §1 Ordynacji: końcówki poniżej 50 gr pomija się, od 50 gr
    zaokrągla w górę (`round()` zaokrągla 2.5 do 2, stąd Decimal)."""
    return int(Decimal(str(round(value, 2))).quantize(Decimal("1"), ROUND_HALF_UP))


# Ostatni rok, który wzór PIT-38 (18) obejmuje wg MF.
FORM_CHECKED_UNTIL_YEAR = 2026


# Pozycje pokazywane na karcie „Do wpisania w deklarację”.
_KEY_POSITIONS = frozenset({"31", "34", "35", "47", "48", "49", "51"})


def _amount_text(value: float, unit: str, whole: bool) -> str:
    if unit == "pct":
        return f"{value:g}%"
    return str(int(value)) if whole else f"{value:.2f}"


def filing_positions(policy: dict, section_g: dict, filing: dict,
                     used_loss_pln: float, tax_rate: float) -> list[dict]:
    """Pozycje formularza w kolejności wzoru — jedno źródło dla karty,
    przewodnika, dossier i eksportów. Sprzedaż i dywidendy pojawiają się
    tylko wtedy, gdy w roku były."""
    positions: list[dict] = []

    def add(pos: str, label: str, value: float, source: str,
            unit: str = "pln", whole: bool = False) -> None:
        positions.append({
            "pos": pos, "label": label, "value": value, "unit": unit, "whole": whole,
            "source": source, "key": pos in _KEY_POSITIONS,
            "amount": _amount_text(value, unit, whole)})

    revenue, cost = policy["revenue_pln"], policy["cost_pln"]
    if revenue or cost:
        for pos_revenue, pos_cost, row in (("22", "23", "Inne przychody"), ("26", "27", "Razem")):
            add(pos_revenue, f"{row} — przychód", revenue,
                "sprzedaże z roku, z prowizją")
            add(pos_cost, f"{row} — koszty", cost,
                "koszt nabycia wg aktywnej polityki i prowizja")
        income = policy["income_pln"]
        if income >= 0:
            add("28", "Dochód", income, "poz. 26 − poz. 27")
        else:
            add("29", "Strata", -income, "poz. 27 − poz. 26")
        if used_loss_pln:
            add("30", "Straty z lat ubiegłych", used_loss_pln,
                "odliczenie zapisane w kreatorze")
        add("31", "Podstawa obliczenia podatku", filing["tax_base_pln"],
            "poz. 28 − poz. 30, pełne złote", whole=True)
        add("32", "Stawka podatku", tax_rate * 100, "ustawienia add-onu", unit="pct")
        add("33", "Podatek od dochodów", filing["tax_base_pln"] * tax_rate,
            "poz. 31 × poz. 32")
        add("34", "Podatek zapłacony za granicą (od sprzedaży)",
            filing["foreign_tax_on_sales_pln"],
            "od sprzedaży akcji nie ma podatku zagranicznego", whole=True)
        add("35", "Podatek należny", filing["tax_pln"],
            "poz. 33 − poz. 34, pełne złote", whole=True)
    if section_g["dividend_count"]:
        add("47", "19% od dywidend zagranicznych", filing["dividend_tax_19_pln"],
            "dywidendy brutto w PLN × 19%")
        add("48", "Podatek zapłacony w Finlandii", filing["dividend_credit_pln"],
            "najwyżej stawka z umowy (15%), nie więcej niż poz. 47")
        add("49", "Różnica do zapłaty od dywidend", filing["dividend_due_pln"],
            "poz. 47 − poz. 48, pełne złote", whole=True)
    add("51", "Podatek do zapłaty", filing["total_pln"],
        "formularz: poz. 35 + 45 + 46 + 49 − 50; add-on liczy tylko 35 i 49", whole=True)
    return positions


def _filing_warnings(conn: sqlite3.Connection, year: int, section_g: dict,
                     income_pln: float, used_loss_pln: float) -> list[str]:
    """Powody, dla których kwot „do wpisania” nie wolno przepisać bez sprawdzenia."""
    warnings = []
    if section_g["missing_rate_count"]:
        warnings.append(
            f"Dywidendy bez kursu NBP: {section_g['missing_rate_count']}. Poz. 47–51 są "
            "zaniżone — nie wpisuj ich, dopóki kurs nie zostanie uzupełniony.")
    if used_loss_pln > max(0.0, income_pln) + 0.005:
        warnings.append(
            f"Odliczona strata ({used_loss_pln:.2f} PLN) przekracza dochód — popraw "
            "odliczenie w kreatorze przed wpisaniem poz. 30.")
    partial = conn.execute(
        "SELECT COUNT(*) FROM sales WHERE strftime('%Y', sale_date) = ? "
        "AND (reported_revenue_pln IS NULL) != (reported_cost_pln IS NULL)",
        (str(year),)).fetchone()[0]
    if partial:
        warnings.append(
            f"Sprzedaże z ręcznie wpisanym tylko przychód albo tylko koszt: {partial}. "
            "Prowizja nie jest przy nich przeniesiona do kosztów — sprawdź poz. 22 i 23.")
    if year > FORM_CHECKED_UNTIL_YEAR:
        warnings.append(
            f"Numery pozycji pochodzą z wzoru PIT-38 (18) za 2025 i 2026 — za {year} rok "
            "sprawdź wzór i broszurę na podatki.gov.pl.")
    return warnings


def _add_sale_fees(conn: sqlite3.Connection, policies: dict, year: int) -> None:
    """`sale_allocations.revenue_pln` jest po prowizji; formularz chce przychód
    brutto i prowizję w kosztach (dochód bez zmian). Sprzedaże z ręcznymi
    `reported_*` zostają dokładnie takie, jak wpisane."""
    fees_pln = round(conn.execute(
        "SELECT COALESCE(SUM(fee_eur * nbp_rate), 0) FROM sales "
        "WHERE strftime('%Y', sale_date) = ? "
        "AND reported_revenue_pln IS NULL AND reported_cost_pln IS NULL",
        (str(year),)).fetchone()[0], 2)
    for data in policies.values():
        data["revenue_pln"] = round(data["revenue_pln"] + fees_pln, 2)
        data["cost_pln"] = round(data["cost_pln"] + fees_pln, 2)
        # Formularz liczy dochód z pokazanych (zaokrąglonych) pozycji.
        data["income_pln"] = round(data["revenue_pln"] - data["cost_pln"], 2)


_EMPTY_SECTION_G = {
    "dividend_count": 0,
    "gross_pln": 0.0,
    "withholding_paid_pln": 0.0,
    "credit_pln": 0.0,
    "belka_pln": 0.0,
    "pl_tax_due_pln": 0.0,
    "reclaimable_from_finland_pln": 0.0,
    "has_estimated": False,
    "missing_rate_count": 0,
}


def _section_g(conn: sqlite3.Connection, cfg: dict, year: int) -> dict:
    rows = conn.execute(
        "SELECT * FROM dividends WHERE strftime('%Y', pay_date) = ? ORDER BY pay_date",
        (str(year),)).fetchall()
    if not rows:
        return dict(_EMPTY_SECTION_G)

    result = dict(_EMPTY_SECTION_G)
    # Krok 0.17.3: liczba WYPŁAT, nie wierszy `dividends` — Computershare drukuje osobny
    # wiersz na każdy koszyk planu (ESPP, LTI) tej samej wypłaty (patrz
    # `taxdiv.payouts()` docstring), więc `len(rows)` liczyłoby np. 5 dywidend zamiast 4.
    result["dividend_count"] = len(taxdiv.payouts(conn, year=year))
    # Krok 20: dywidendy z odtworzonym brutto/podatkiem u źródła (Vested Dividend
    # Shares, lata bez sekcji transakcyjnej — patrz importers/computershare_pdf.py).
    # Krok 30: sygnał "to szacunek" wydzielony do taxdiv.is_estimated() (współdzielony
    # z dividend_outlook.py, który go potrzebuje do tego samego rozstrzygnięcia).
    result["has_estimated"] = any(taxdiv.is_estimated(row) for row in rows)
    for row in rows:
        result["gross_pln"] += row["gross_pln"] or 0.0
        t = taxdiv.compute_dividend_tax_pln(row, cfg)
        if t["pl_tax_due_pln"] is None:
            result["missing_rate_count"] += 1
            continue
        result["withholding_paid_pln"] += t["withholding_paid_pln"]
        result["credit_pln"] += t["credit_pln"]
        result["belka_pln"] += t["belka_pln"]
        result["pl_tax_due_pln"] += t["pl_tax_due_pln"]
        result["reclaimable_from_finland_pln"] += t["reclaimable_from_finland_pln"]

    for key in result:
        if key not in ("dividend_count", "has_estimated", "missing_rate_count"):
            result[key] = round(result[key], 2)
    return result


def _sale_trace(conn: sqlite3.Connection, year: int) -> list[dict]:
    rows = conn.execute(
        "SELECT sa.id AS alloc_id, sa.quantity, sa.cost_pln, sa.revenue_pln, "
        "s.sale_date, s.nbp_rate AS sale_nbp_rate, s.nbp_rate_date AS sale_nbp_rate_date, "
        "l.id AS lot_id, l.acquired_date, l.lot_type, "
        "l.nbp_rate AS lot_nbp_rate, l.nbp_rate_date AS lot_nbp_rate_date "
        "FROM sale_allocations sa "
        "JOIN sales s ON s.id = sa.sale_id "
        "JOIN lots l ON l.id = sa.lot_id "
        "WHERE strftime('%Y', s.sale_date) = ? "
        "ORDER BY s.sale_date, sa.id",
        (str(year),)).fetchall()
    return [dict(r) for r in rows]


def annual_report(conn: sqlite3.Connection, cfg: dict, year: int) -> dict:
    """Zwraca pełny raport PIT-38 za `year`: `policies` (poz. C, trzy
    polityki kosztu naraz), `section_g` (dywidendy w PLN), `pit_zg`
    (dochód zagraniczny z Finlandii), `sale_trace` (ślad obliczeń per
    alokacja sprzedaży-lotu). Pusty rok zwraca wyzerowane sekcje, nie
    wyjątek — użytkownik może otworzyć raport za rok, w którym jeszcze
    nic się nie wydarzyło."""
    policies = taxpolicy.compute_all_policies(conn, cfg, year=year)
    section_g = _section_g(conn, cfg, year)
    form_layout = year >= FORM_LAYOUT_FROM_YEAR
    if form_layout:
        _add_sale_fees(conn, policies, year)

    # Krok 17: "ile finalnie wpisać w deklarację" wg AKTYWNEJ polityki kosztu —
    # poz. C (kapitały) + sekcja G (dopłata z dywidend zagranicznych) razem.
    active_policy = cfg.get("cost_basis_policy", DEFAULT_COST_BASIS_POLICY)

    # Krok 27 (2/6): pomniejszenie podatku poz. C o straty z lat ubiegłych —
    # ale WYŁĄCZNIE o to, co user już jawnie zadeklarował przez
    # `tax/losses.py::record_deduction()` (`total_used_this_year_pln`), NIE
    # o maksymalne możliwe odliczenie (`total_remaining_pln`/`max_deduction_pln`
    # per item). Strata dostępna != strata użyta — to świadoma decyzja
    # podatnika (bywa korzystniej zostawić stratę na rok z wyższym dochodem),
    # silnik nie ma cichaczem zakładać maksimum za użytkownika.
    loss_info = taxlosses.available_for_year(conn, cfg, year, policy=active_policy)
    used_this_year_pln = loss_info["total_used_this_year_pln"]
    tax_rate = cfg.get("pl_capital_gains_tax_pct", 19.0) / 100
    income_after_loss_pln = max(
        0.0, policies[active_policy]["income_pln"] - used_this_year_pln)
    tax_after_loss_pln = round(income_after_loss_pln * tax_rate, 2)

    total_due_pln = round(tax_after_loss_pln + section_g["pl_tax_due_pln"], 2)

    filing = None
    guide = None
    if form_layout:
        tax_base = whole_zloty(income_after_loss_pln)
        tax = whole_zloty(tax_base * tax_rate)
        # Jak na formularzu: poz. 47 − poz. 48, nie suma dopłat z wierszy.
        dividend_due = whole_zloty(
            max(0.0, section_g["belka_pln"] - section_g["credit_pln"]))
        filing = {"tax_base_pln": tax_base, "foreign_tax_on_sales_pln": 0,
                  "tax_pln": tax,
                  "dividend_tax_19_pln": section_g["belka_pln"],
                  "dividend_credit_pln": section_g["credit_pln"],
                  "dividend_due_pln": dividend_due, "total_pln": tax + dividend_due,
                  "warnings_pl": _filing_warnings(
                      conn, year, section_g, policies[active_policy]["income_pln"],
                      used_this_year_pln)}
        # Do zapłaty jest poz. 51, nie suma w groszach (gotówka, kreator, integralność).
        total_due_pln = filing["total_pln"]
        data = policies[active_policy]
        filing["positions"] = filing_positions(
            data, section_g, filing, used_this_year_pln, tax_rate)
        # Rok bez zdarzeń nie ma czego wpisywać.
        if data["revenue_pln"] or data["cost_pln"] or section_g["dividend_count"]:
            guide = filing["positions"]

    loss_carryforward = {
        **loss_info,
        "income_after_loss_pln": round(income_after_loss_pln, 2),
        "tax_after_loss_pln": tax_after_loss_pln,
        "tax_before_loss_pln": policies[active_policy]["tax_pln"],
    }

    return {
        "foreign_tax_warning_pl": FOREIGN_TAX_WARNING_PL,
        "year": year,
        "policies": policies,
        "section_g": section_g,
        "pit_zg": _pit_zg_not_required(policies[active_policy]["income_pln"])
        if form_layout else {
            "country": "Finlandia",
            "foreign_income_pln": section_g["gross_pln"],
            "foreign_tax_paid_pln": section_g["withholding_paid_pln"],
        },
        "sale_trace": _sale_trace(conn, year),
        "loss_carryforward": loss_carryforward,
        "total_due_pln": total_due_pln,
        "filing": filing,
        "guide": guide,
    }
