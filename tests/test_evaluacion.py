"""El intervalo debe excluir el cero solo cuando la mejora es real."""

import numpy as np
import pandas as pd

from usdp.evaluacion import intervalo


def errores(escala_modelo: float, semilla: int) -> pd.DataFrame:
    azar = np.random.default_rng(semilla)
    horas = pd.date_range("2026-10-15", periods=24 * 60, freq="h")
    return pd.DataFrame(
        {
            "real": 0.0,
            "modelo": azar.normal(0, escala_modelo, len(horas)),
            "clima": azar.normal(0, 1.0, len(horas)),
            "dia": horas.normalize(),
        },
        index=horas,
    )


def test_detecta_una_mejora_real() -> None:
    _, bajo, _ = intervalo(errores(escala_modelo=0.7, semilla=0), "clima")
    assert bajo > 0


def test_rara_vez_inventa_una_mejora() -> None:
    falsas = 0
    for semilla in range(100):
        _, bajo, _ = intervalo(errores(escala_modelo=1.0, semilla=semilla), "clima")
        falsas += bajo > 0
    assert falsas <= 10
