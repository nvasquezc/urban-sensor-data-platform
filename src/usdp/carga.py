"""Carga los registros de la estación en PostgreSQL."""

import argparse
from pathlib import Path

import pandas as pd
import psycopg
from uestation.qc import aplicar_qc

CONEXION = "postgresql://ues:ues_local@127.0.0.1:5432/ues"

# Columna en PostgreSQL -> columna en el Parquet
COLUMNAS = {
    "nodo_id": "id",
    "t_fin": "t_fin",
    "firmware": "v",
    "arranque": "boot",
    "secuencia": "seq",
    "temp_c": "temp_c.prom",
    "hr_pct": "hr_pct.prom",
    "p_hpa": "p_hpa.prom",
    "n_muestras": "temp_c.n",
    "rssi_dbm": "diag.rssi",
    "heap_b": "diag.heap",
    "causa_reset": "diag.reset",
    "qc_ok": "qc_ok",
}


def preparar(crudo: pd.DataFrame) -> pd.DataFrame:
    """Marca la calidad de cada registro y deja solo las columnas de la tabla."""
    marcado: pd.DataFrame = aplicar_qc(crudo, devolver_marcas=True)[0]
    tabla = marcado[list(COLUMNAS.values())].set_axis(list(COLUMNAS), axis=1)
    tabla = tabla.dropna(subset=["t_fin"]).astype(object)
    return tabla.where(tabla.notna(), None)


def cargar(crudo: pd.DataFrame, conexion: str = CONEXION) -> None:
    """Inserta los registros en una transacción: entran todos o ninguno."""
    tabla = preparar(crudo)
    nodos = crudo[["id", "plat"]].drop_duplicates("id")
    nombres = ", ".join(COLUMNAS)
    huecos = ", ".join(["%s"] * len(COLUMNAS))

    with psycopg.connect(conexion) as con, con.cursor() as cur:
        cur.executemany(
            "INSERT INTO nodo VALUES (%s, %s) ON CONFLICT DO NOTHING",
            nodos.to_numpy().tolist(),
        )
        cur.executemany(
            f"INSERT INTO medicion ({nombres}) VALUES ({huecos}) ON CONFLICT DO NOTHING",
            tabla.to_numpy().tolist(),
        )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archivo", type=Path)
    ap.add_argument("--hasta", help="fecha local AAAA-MM-DD, excluida")
    args = ap.parse_args()

    crudo = pd.read_parquet(args.archivo)
    if args.hasta:
        crudo = crudo[crudo["t_fin"] < pd.Timestamp(args.hasta, tz="America/Bogota")]
    cargar(crudo)
    print(f"Registros leídos del archivo: {len(crudo)}")


if __name__ == "__main__":
    main()
