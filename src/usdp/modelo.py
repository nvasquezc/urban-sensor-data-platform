"""Primer modelo: climatología más una parte de la desviación de ayer."""

import numpy as np
import pandas as pd
import psycopg

from usdp.carga import CONEXION

DIAS_MINIMOS = 7  # días previos para calcular lo normal de cada hora
DIAS_AJUSTE = 21  # días previos para estimar phi

CONSULTA = """
    SELECT hora_local, temp_c
    FROM medicion_horaria
    WHERE n_intervalos >= 10
    ORDER BY hora_local
"""


def leer(conexion: str = CONEXION) -> pd.Series:
    """Temperatura media por hora, indexada por hora local."""
    with psycopg.connect(conexion) as con:
        filas = con.execute(CONSULTA).fetchall()
    df = pd.DataFrame(filas, columns=["hora", "temp_c"])
    return df.set_index("hora")["temp_c"]


def pronosticar(temp: pd.Series) -> pd.DataFrame:
    """Pronostica cada hora usando solo días anteriores al pronosticado."""
    t = temp.rename("real").to_frame()
    horas = pd.DatetimeIndex(t.index)
    un_dia_antes = horas - pd.Timedelta(days=1)

    por_hora = t.groupby(horas.hour)["real"]
    t["clima"] = por_hora.transform(lambda x: x.expanding(DIAS_MINIMOS).mean().shift())
    t["ayer"] = t["real"].reindex(un_dia_antes).to_numpy()
    t["desvio"] = t["real"] - t["clima"]
    t["desvio_ayer"] = t["desvio"].reindex(un_dia_antes).to_numpy()
    t["dia"] = horas.normalize()
    t = t.dropna()

    primero = t["dia"].min() + pd.Timedelta(days=DIAS_AJUSTE)
    t["phi"] = np.nan
    for dia in t.loc[t["dia"] >= primero, "dia"].unique():
        pasado = t[t["dia"] < dia]
        phi = (pasado["desvio"] * pasado["desvio_ayer"]).sum() / (pasado["desvio_ayer"] ** 2).sum()
        t.loc[t["dia"] == dia, "phi"] = phi

    t = t.dropna()
    t["modelo"] = t["clima"] + t["phi"] * t["desvio_ayer"]
    return t


def main() -> None:
    t = pronosticar(leer())
    print(f"Horas evaluadas: {len(t)} en {t['dia'].nunique()} días")
    print(f"phi: primero {t['phi'].iloc[0]:.2f}, último {t['phi'].iloc[-1]:.2f}")
    for nombre in ["ayer", "clima", "modelo"]:
        print(f"MAE {nombre:7s} {(t['real'] - t[nombre]).abs().mean():.3f} °C")


if __name__ == "__main__":
    main()
