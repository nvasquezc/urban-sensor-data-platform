# Visión y alcance

**Proyecto:** Urban Sensor Data Platform
**Autor:** Néstor Oswaldo Vásquez Castro · ORCID 0009-0003-6483-790X
**Estado:** en construcción

---

## 1. El problema

Un sensor de bajo costo entrega miles de registros, pero no decisiones. Entre ambos
hay cortes de energía, intervalos incompletos, reinicios y una autocorrelación que
hace parecer abundante una muestra que no lo es. Un pronóstico construido sin tratar
esos defectos puede verse bien y no servir.

## 2. Qué se busca responder

> ¿Cuánto mejora un modelo el pronóstico de temperatura a 24 h frente a repetir lo
> observado, y con cuánta confianza se puede afirmar con los datos de un solo nodo?

Una respuesta negativa también es un resultado y se reportará.

## 3. Relación con la estación

[Urban Environmental Station](https://github.com/nvasquezc/urban-environmental-station)
es el instrumento: mide, agrega y conserva. Este repositorio consume sus datos y no
modifica el firmware ni el análisis metrológico.

## 4. Alcance

### Dentro

- Modelo relacional, carga repetible y control de calidad.
- Pronóstico con incertidumbre, evaluado contra líneas base.
- Servicio del pronóstico por API y tablero.
- Pruebas, integración continua y despliegue.

### Fuera

- Calibración del sensor o estimación de su deriva.
- Conclusiones sobre el clima de Bogotá: hay un nodo, sin calibrar.
- Uso del canal de sonido, que no es trazable.
