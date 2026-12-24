-- Persistencia: la media de las 23 h se mantiene durante todo el día siguiente.
SELECT
    count(*) AS horas,
    round(avg(abs(h.temp_c - ultima.temp_c))::numeric, 3) AS mae
FROM medicion_horaria AS h
JOIN medicion_horaria AS ultima
  ON ultima.nodo_id = h.nodo_id
 AND ultima.hora_local = date_trunc('day', h.hora_local) - interval '1 hour'
WHERE h.n_intervalos >= 10
  AND ultima.n_intervalos >= 10;
