-- Esquema de la estación ambiental. Puede ejecutarse varias veces.

CREATE TABLE IF NOT EXISTS nodo (
    nodo_id    text PRIMARY KEY,
    plataforma text NOT NULL
);

CREATE TABLE IF NOT EXISTS medicion (
    nodo_id     text        NOT NULL REFERENCES nodo,
    t_fin       timestamptz NOT NULL,
    firmware    text        NOT NULL,
    arranque    integer     NOT NULL,
    secuencia   integer     NOT NULL,
    temp_c      double precision,
    hr_pct      double precision,
    p_hpa       double precision,
    n_muestras  integer,
    rssi_dbm    double precision,
    heap_b      integer,
    causa_reset text,
    qc_ok       boolean     NOT NULL,
    PRIMARY KEY (nodo_id, t_fin),
    CONSTRAINT valido_plausible CHECK (
        NOT qc_ok OR (
            temp_c IS NOT NULL AND temp_c BETWEEN -20 AND 60
            AND hr_pct IS NOT NULL AND hr_pct BETWEEN 0 AND 100
            AND p_hpa IS NOT NULL AND p_hpa BETWEEN 500 AND 1100
        )
    )
);
