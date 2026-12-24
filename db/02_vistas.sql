-- Media horaria en hora local. n_intervalos (máximo 12) mide la cobertura.
CREATE OR REPLACE VIEW medicion_horaria AS
SELECT
    nodo_id,
    date_trunc('hour', (t_fin - interval '5 minutes') AT TIME ZONE 'America/Bogota') AS hora_local,
    count(*)    AS n_intervalos,
    avg(temp_c) AS temp_c
FROM medicion
WHERE qc_ok
GROUP BY 1, 2;
