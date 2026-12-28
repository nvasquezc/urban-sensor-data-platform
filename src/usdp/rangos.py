"""Rangos de predicción del 95 % a partir de los errores de días anteriores."""

import numpy as np
import pandas as pd

from usdp.modelo import leer, pronosticar

NIVEL = 0.95
DIAS_CALIBRACION = 20


def margen(errores: np.ndarray) -> float:
    """Error que solo se superaría cerca del 5 % de las veces."""
    n = len(errores)
    puesto = min(int(np.ceil((n + 1) * NIVEL)), n)
    return float(np.sort(errores)[puesto - 1])


def agregar_rangos(t: pd.DataFrame) -> pd.DataFrame:
    """Agrega el margen único y el margen por hora, calculados solo con el pasado."""
    t = t.copy()
    t["hora"] = pd.DatetimeIndex(t.index).hour
    t["error"] = (t["real"] - t["modelo"]).abs()
    t["unico"] = np.nan
    t["por_hora"] = np.nan

    for dia in t["dia"].unique():
        pasado = t[t["dia"] < dia]
        for hora in t.loc[t["dia"] == dia, "hora"]:
            errores = pasado.loc[pasado["hora"] == hora, "error"].to_numpy()
            if len(errores) >= DIAS_CALIBRACION:
                fila = (t["dia"] == dia) & (t["hora"] == hora)
                t.loc[fila, "unico"] = margen(pasado["error"].to_numpy())
                t.loc[fila, "por_hora"] = margen(errores)
    return t.dropna()


def main() -> None:
    t = agregar_rangos(pronosticar(leer()))
    mediodia = t["hora"].between(10, 14)
    print(f"{len(t)} horas en {t['dia'].nunique()} días")
    for metodo in ["unico", "por_hora"]:
        acierto = t["error"] <= t[metodo]
        for franja, filtro in [
            ("todo el día", mediodia | ~mediodia),
            ("10 a 14 h", mediodia),
            ("resto", ~mediodia),
        ]:
            print(
                f"{metodo:8s} | {franja:11s} | cobertura {acierto[filtro].mean():.1%} | "
                f"margen medio ±{t.loc[filtro, metodo].mean():.2f} °C"
            )


if __name__ == "__main__":
    main()
