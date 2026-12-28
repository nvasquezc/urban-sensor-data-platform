# Protocolo de evaluación

**Estado:** borrador. Se cierra antes de entrenar el primer modelo; todo cambio
posterior se registra en §7 con su motivo.

---

## 1. Por qué se escribe antes

Elegir la métrica o la partición después de ver los resultados permite encontrar una
mejora donde no la hay. Este documento fija las reglas primero.

## 2. Tarea

| Elemento | Definición |
|---|---|
| Variable | Temperatura media horaria, en °C |
| Horizonte | 1 a 24 h |
| Información disponible | Solo registros anteriores al origen del pronóstico |
| Hora incluida | Al menos 10 de 12 intervalos de 5 min válidos |

## 3. Partición temporal

| Conjunto | Período | Uso |
|---|---|---|
| Desarrollo | 15 de septiembre a 14 de diciembre de 2026 | Ajuste y validación con origen móvil |
| Prueba | Desde la reanudación del registro, a finales de diciembre de 2026 | Una sola evaluación final |

No hay partición aleatoria: con autocorrelación, mezclar instantes vecinos entre
entrenamiento y prueba filtra información.

**Condición:** si el nodo cambió de sitio al reanudarse el registro, la prueba mide
transferencia a otro lugar y no desempeño en el mismo. Se verifica antes de usarla.

## 4. Líneas base

1. **Persistencia:** la última hora observada se mantiene.
2. **Persistencia diaria:** la misma hora del día anterior.
3. **Climatología horaria:** la media de esa hora en el entrenamiento.

## 5. Métricas

- **MAE** en °C, por horizonte. Es la métrica principal: se lee en unidades físicas.
- **RMSE**, sensible a los errores grandes.
- **Destreza:** 1 − MAE(modelo) / MAE(línea base). Positiva si el modelo mejora.
- **Cobertura y ancho** de los intervalos de predicción del 95 %.

## 6. Criterio de decisión

Un modelo se acepta si su destreza frente a la **mejor** línea base es positiva y el
intervalo de confianza del 95 % excluye el cero. El intervalo se estima con remuestreo
por bloques de días completos, porque los errores de horas vecinas no son
independientes.

## 7. Cambios al protocolo

| Fecha | Cambio | Motivo |
|---|---|---|
| 2026-12-23 | Bloques de 3 días consecutivos; se reportan también 1 y 7 | Los días vecinos están correlacionados. Fijado antes de calcular el intervalo |
| 2026-12-27 | Rangos del 95 %: se acepta un método si su cobertura queda entre 90 % y 99 % tanto de 10 a 14 h como en el resto; si pasan ambos, gana el más angosto | Una buena cobertura promedio puede esconder fallas al mediodía. Fijado antes de calcular los rangos |
