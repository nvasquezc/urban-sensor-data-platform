-- Líneas base a 24 h, comparadas sobre las mismas horas.
WITH completas AS (
    SELECT * FROM medicion_horaria WHERE n_intervalos >= 10
),
pronosticos AS (
    SELECT
        hoy.hora_local,
        hoy.temp_c AS real,
        ayer.temp_c AS persistencia_diaria,
        avg(hoy.temp_c) OVER pasado AS climatologia,
        count(*) OVER pasado AS dias_previos
    FROM completas AS hoy
    LEFT JOIN completas AS ayer
      ON ayer.nodo_id = hoy.nodo_id
     AND ayer.hora_local = hoy.hora_local - interval '24 hours'
    WINDOW pasado AS (
        PARTITION BY hoy.nodo_id, extract(hour FROM hoy.hora_local)
        ORDER BY hoy.hora_local
        ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
    )
)
SELECT
    CASE
        WHEN extract(hour FROM hora_local) BETWEEN 10 AND 14 THEN '10 a 14 h'
        ELSE 'resto del día'
    END AS franja,
    count(*) AS horas,
    round(avg(abs(real - persistencia_diaria))::numeric, 3) AS mae_ayer,
    round(avg(abs(real - climatologia))::numeric, 3) AS mae_climatologia
FROM pronosticos
WHERE persistencia_diaria IS NOT NULL
  AND dias_previos >= 7
GROUP BY ROLLUP (1)
ORDER BY 1;
