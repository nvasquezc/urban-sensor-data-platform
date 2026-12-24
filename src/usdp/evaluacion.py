"""Intervalo de confianza de la destreza, con remuestreo por bloques de días."""

import numpy as np
import pandas as pd

from usdp.modelo import leer, pronosticar

DIAS_BLOQUE = 3
REPETICIONES = 10_000


def destreza(error_modelo: float, error_base: float) -> float:
    """Fracción del error de la línea base que el modelo elimina."""
    return 1 - error_modelo / error_base


def intervalo(
    t: pd.DataFrame, base: str, dias_bloque: int = DIAS_BLOQUE
) -> tuple[float, float, float]:
    """Destreza frente a `base` y límites de su intervalo del 95 %."""
    errores = pd.DataFrame(
        {
            "modelo": (t["real"] - t["modelo"]).abs(),
            "base": (t["real"] - t[base]).abs(),
        }
    )
    por_dia = errores.groupby(t["dia"]).sum().to_numpy()
    n = len(por_dia)

    azar = np.random.default_rng(42)
    n_bloques = int(np.ceil(n / dias_bloque))
    inicios = azar.integers(0, n, size=(REPETICIONES, n_bloques))
    dias = (inicios[:, :, None] + np.arange(dias_bloque)) % n
    dias = dias.reshape(REPETICIONES, -1)[:, :n]

    sumas = por_dia[dias].sum(axis=1)
    simuladas = 1 - sumas[:, 0] / sumas[:, 1]
    bajo, alto = np.percentile(simuladas, [2.5, 97.5])
    total = por_dia.sum(axis=0)
    return destreza(total[0], total[1]), float(bajo), float(alto)


def main() -> None:
    t = pronosticar(leer())
    print(f"{len(t)} horas en {t['dia'].nunique()} días")
    for base in ["clima", "ayer"]:
        for dias_bloque in [1, 3, 7]:
            d, bajo, alto = intervalo(t, base, dias_bloque)
            print(
                f"frente a {base:5s} | bloques de {dias_bloque} d | "
                f"destreza {d:+.3f} | IC 95 % [{bajo:+.3f}, {alto:+.3f}]"
            )


if __name__ == "__main__":
    main()
