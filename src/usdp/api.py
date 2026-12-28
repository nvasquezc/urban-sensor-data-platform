"""API: pronóstico del día siguiente, hora por hora y con su rango."""

from datetime import date

import pandas as pd
import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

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


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@app.get("/pronostico")
def pronostico() -> Pronostico:
    try:
        temp = leer()
    except psycopg.OperationalError as error:
        raise HTTPException(503, "La base de datos no responde") from error

    t = siguiente_dia(temp)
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
