"""La API debe responder el pronóstico correcto y fallar con claridad."""

import numpy as np
import pandas as pd
import psycopg
import pytest
from fastapi.testclient import TestClient

from usdp import api
from usdp.modelo import pronosticar

cliente = TestClient(api.app)


def serie(dias: int = 70) -> pd.Series:
    azar = np.random.default_rng(0)
    horas = pd.date_range("2026-09-16", periods=24 * dias, freq="h")
    ciclo = 22 - 3 * np.cos(2 * np.pi * horas.hour / 24)
    return pd.Series(ciclo + azar.normal(0, 1, len(horas)), index=horas)


def test_coincide_con_el_modelo_evaluado() -> None:
    completa = serie(70)
    dia = pd.Timestamp("2026-09-16") + pd.Timedelta(days=69)
    esperado = pronosticar(completa).query("dia == @dia")["modelo"]
    servido = api.siguiente_dia(completa[completa.index < dia])["modelo"]
    pd.testing.assert_series_equal(servido, esperado, check_freq=False)


def test_responde_24_horas_con_rango(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(api, "leer", serie)
    respuesta = cliente.get("/pronostico")
    assert respuesta.status_code == 200
    horas = respuesta.json()["horas"]
    assert [h["hora"] for h in horas] == list(range(24))
    assert all(h["minimo"] < h["temp_c"] < h["maximo"] for h in horas)


def test_avisa_si_la_base_no_responde(monkeypatch: pytest.MonkeyPatch) -> None:
    def caida() -> pd.Series:
        raise psycopg.OperationalError

    monkeypatch.setattr(api, "leer", caida)
    assert cliente.get("/pronostico").status_code == 503


def test_historial_coincide_con_la_evaluacion(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(api, "leer", serie)
    respuesta = cliente.get("/historial").json()
    horas = respuesta["horas"]
    errores = [abs(h["modelo"] - h["real"]) for h in horas if h["modelo"] and h["real"]]
    t = pronosticar(serie())
    assert len(errores) == len(t)
    assert np.mean(errores) == pytest.approx((t["modelo"] - t["real"]).abs().mean())
    assert sum(h["dia"] == respuesta["pronostico"] for h in horas) == 24


def test_el_tablero_carga() -> None:
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    assert "text/html" in respuesta.headers["content-type"]
