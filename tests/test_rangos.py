"""Los rangos deben acertar cerca del 95 % y no mirar el futuro."""

import numpy as np
import pandas as pd

from usdp.rangos import agregar_rangos, margen


def pronosticos(dias: int) -> pd.DataFrame:
    """Errores inventados: el triple de grandes entre las 10 y las 14 h."""
    azar = np.random.default_rng(0)
    horas = pd.date_range("2026-10-15", periods=24 * dias, freq="h")
    escala = np.where((horas.hour >= 10) & (horas.hour <= 14), 1.5, 0.5)
    return pd.DataFrame(
        {"real": azar.normal(0, escala), "modelo": 0.0, "dia": horas.normalize()}, index=horas
    )


def test_margen_con_ejemplo_a_mano() -> None:
    assert margen(np.arange(1.0, 101.0)) == 96.0


def test_por_hora_acierta_tambien_al_mediodia() -> None:
    t = agregar_rangos(pronosticos(120))
    mediodia = t[t["hora"].between(10, 14)]
    por_hora = (mediodia["error"] <= mediodia["por_hora"]).mean()
    unico = (mediodia["error"] <= mediodia["unico"]).mean()
    assert 0.92 < por_hora < 0.98
    assert unico < 0.90


def test_no_usa_el_futuro() -> None:
    original = pronosticos(40)
    alterado = original.copy()
    dia = original["dia"].unique()[30]
    alterado.loc[alterado["dia"] >= dia, "real"] += 50
    a, b = agregar_rangos(original), agregar_rangos(alterado)
    columnas = ["unico", "por_hora"]
    pd.testing.assert_frame_equal(
        a.loc[a["dia"] == dia, columnas], b.loc[b["dia"] == dia, columnas]
    )
