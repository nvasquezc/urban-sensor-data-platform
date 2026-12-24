"""El modelo no puede usar información del día que pronostica ni posterior."""

import numpy as np
import pandas as pd

from usdp.modelo import pronosticar


def serie(dias: int = 60) -> pd.Series:
    azar = np.random.default_rng(0)
    horas = pd.date_range("2026-09-16", periods=24 * dias, freq="h")
    ciclo = 22 - 3 * np.cos(2 * np.pi * horas.hour / 24)
    return pd.Series(ciclo + azar.normal(0, 1, len(horas)), index=horas)


def test_no_usa_el_futuro() -> None:
    temp = serie()
    corte = pd.Timestamp("2026-11-01")
    alterada = temp.copy()
    alterada[alterada.index >= corte] += 50

    dia = slice("2026-11-01 00:00", "2026-11-01 23:00")
    original = pronosticar(temp).loc[dia, "modelo"]
    con_futuro_distinto = pronosticar(alterada).loc[dia, "modelo"]

    assert len(original) == 24
    pd.testing.assert_series_equal(original, con_futuro_distinto)
