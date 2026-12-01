"""Domyślna polityka kosztu nabycia żyje w jednym miejscu: settings.DEFAULT_COST_BASIS_POLICY.

Test pilnuje, że w pakiecie nie wracają zapasowe literały polityki
(`cfg.get("cost_basis_policy", "own_...")`, domyślny parametr `str = "own_only"`,
indeks `["own_only"]`) i że DEFAULTS korzysta ze stałej.
"""
from __future__ import annotations

from pathlib import Path

from nokia_tracker import settings

PKG_DIR = Path(__file__).resolve().parents[1] / "nokia_tracker"

ZAPASY = (
    '"cost_basis_policy", "own_',
    '["own_only"]',
    'str = "own_only"',
)


def test_defaults_korzysta_ze_stalej():
    assert settings.DEFAULTS["cost_basis_policy"] == settings.DEFAULT_COST_BASIS_POLICY


def test_stala_ma_wartosc_own_plus_drip():
    assert settings.DEFAULT_COST_BASIS_POLICY == "own_plus_drip"


def test_brak_zapasowych_literalow_polityki_w_pakiecie():
    trafienia = []
    for plik in sorted(PKG_DIR.rglob("*.py")):
        for nr, linia in enumerate(plik.read_text(encoding="utf-8").splitlines(), 1):
            for wzorzec in ZAPASY:
                if wzorzec in linia:
                    trafienia.append(f"{plik.relative_to(PKG_DIR)}:{nr}: {linia.strip()}")
    assert trafienia == []
