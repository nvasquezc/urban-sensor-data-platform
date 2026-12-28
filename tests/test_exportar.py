"""La página publicada debe leer el archivo de datos y no la API."""

from pathlib import Path

from usdp import exportar


def test_pagina_publicada_no_depende_de_la_api() -> None:
    tablero = Path(exportar.__file__).with_name("tablero.html").read_text(encoding="utf-8")
    publicada = exportar.pagina(tablero)
    assert 'fetch("historial.json")' in publicada
    assert 'href="docs"' not in publicada
