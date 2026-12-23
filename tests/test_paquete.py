"""Comprueba que el entorno instala el paquete y expone su versión."""

import re

import usdp


def test_version_semantica() -> None:
    assert re.fullmatch(r"\d+\.\d+\.\d+", usdp.__version__)
