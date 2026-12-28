"""Publica el tablero como sitio estático: una página y su archivo de datos."""

from pathlib import Path

from usdp.api import historial

DESTINO = Path("docs")
CAMBIOS = {
    'fetch("historial")': 'fetch("historial.json")',
    '<a href="docs">API</a> · ': "",
}


def pagina(html: str) -> str:
    """Adapta el tablero para leer un archivo en lugar de la API."""
    for viejo, nuevo in CAMBIOS.items():
        if viejo not in html:
            raise ValueError(f"El tablero ya no contiene: {viejo}")
        html = html.replace(viejo, nuevo)
    return html


def main() -> None:
    datos = historial()
    for hora in datos.horas:
        for campo in ("real", "modelo", "clima", "minimo", "maximo"):
            valor = getattr(hora, campo)
            setattr(hora, campo, None if valor is None else round(valor, 3))

    tablero = Path(__file__).with_name("tablero.html").read_text(encoding="utf-8")
    (DESTINO / "index.html").write_text(pagina(tablero), encoding="utf-8")
    (DESTINO / "historial.json").write_text(datos.model_dump_json(), encoding="utf-8")
    (DESTINO / ".nojekyll").touch()
    print(f"Publicadas {len(datos.horas)} horas en {DESTINO}/")


if __name__ == "__main__":
    main()
