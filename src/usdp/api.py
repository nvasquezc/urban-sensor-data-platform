"""API: pronóstico del día siguiente, hora por hora y con su rango."""

from datetime import date
from pathlib import Path

import pandas as pd
import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from usdp.evaluacion import intervalo
from usdp.modelo import leer, pronosticar
from usdp.rangos import agregar_rangos

app = FastAPI(title="Urban Sensor Data Platform", version="0.1.0")


class Hora(BaseModel):
    hora: int
    temp_c: float
    minimo: float
    maximo: float


class Pronostico(BaseModel):
    dia: date
    datos_hasta: date
    nivel: float
    horas: list[Hora]


class HoraHistorica(BaseModel):
    dia: date
    hora: int
    real: float | None
    modelo: float | None
    clima: float | None
    minimo: float | None
    maximo: float | None


class Historial(BaseModel):
    pronostico: date
    datos_hasta: date
    mejora: float
    mejora_min: float
    mejora_max: float
    horas: list[HoraHistorica]


def siguiente_dia(temp: pd.Series) -> pd.DataFrame:
    """Pronostica el día posterior al último día completo de la serie."""
    dias = pd.DatetimeIndex(temp.index).normalize()
    horas_por_dia = temp.groupby(dias).size()
    ultimo = horas_por_dia[horas_por_dia == 24].index.max()
    dia = ultimo + pd.Timedelta(days=1)

    # El día pronosticado entra con ceros: el modelo nunca lee su valor real.
    futuro = pd.Series(0.0, index=pd.date_range(dia, periods=24, freq="h"))
    conocido = temp[temp.index < dia]
    t = agregar_rangos(pronosticar(pd.concat([conocido, futuro])))
    resultado: pd.DataFrame = t[t["dia"] == dia]
    return resultado


def leer_o_avisar() -> pd.Series:
    """Lee la serie; si la base no responde, avisa con un 503."""
    try:
        return leer()
    except psycopg.OperationalError as error:
        raise HTTPException(503, "La base de datos no responde") from error


@app.get("/", include_in_schema=False)
def tablero() -> FileResponse:
    return FileResponse(Path(__file__).with_name("tablero.html"))


@app.get("/historial")
def historial() -> Historial:
    """Lo medido y lo que el modelo habría pronosticado cada día."""
    temp = leer_o_avisar()
    futuro = siguiente_dia(temp)
    evaluado = pronosticar(temp)
    con_rango = agregar_rangos(evaluado)
    mejora, bajo, alto = intervalo(evaluado, "clima")

    # combine_first conserva lo evaluado y completa con el día pronosticado.
    t = evaluado[["modelo", "clima"]].combine_first(futuro[["modelo", "clima"]])
    margen = con_rango["por_hora"].combine_first(futuro["por_hora"])
    t = t.join(temp.rename("real"), how="outer").join(margen.rename("margen"))
    t["minimo"] = t["modelo"] - t["margen"]
    t["maximo"] = t["modelo"] + t["margen"]

    columnas = ["real", "modelo", "clima", "minimo", "maximo"]
    filas = t[columnas].astype(object).where(t[columnas].notna(), None)
    dia = futuro["dia"].iloc[0]
    return Historial(
        pronostico=dia.date(),
        datos_hasta=temp.index.max().date(),
        mejora=mejora,
        mejora_min=bajo,
        mejora_max=alto,
        horas=[
            HoraHistorica(dia=m.date(), hora=m.hour, **dict(zip(columnas, v, strict=True)))
            for m, v in zip(pd.DatetimeIndex(t.index), filas.to_numpy(), strict=True)
        ],
    )


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@app.get("/pronostico")
def pronostico() -> Pronostico:
    t = siguiente_dia(leer_o_avisar())
    dia = t["dia"].iloc[0]
    return Pronostico(
        dia=dia.date(),
        datos_hasta=(dia - pd.Timedelta(days=1)).date(),
        nivel=0.95,
        horas=[
            Hora(
                hora=hora,
                temp_c=round(centro, 1),
                minimo=round(centro - margen, 1),
                maximo=round(centro + margen, 1),
            )
            for hora, centro, margen in zip(t["hora"], t["modelo"], t["por_hora"], strict=True)
        ],
    )
