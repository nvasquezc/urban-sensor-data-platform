# Urban Sensor Data Platform

[![CI](https://github.com/nvasquezc/urban-sensor-data-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/nvasquezc/urban-sensor-data-platform/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)

Del sensor a la decisión: datos ambientales medidos en campo, convertidos en un
pronóstico de temperatura con incertidumbre declarada y evaluado contra líneas base.

> **In English.** An end-to-end data platform for a low-cost environmental station I
> designed and deployed in Bogotá: relational storage, data quality control,
> probabilistic forecasting evaluated against naive baselines, and deployment. Work in
> progress; the status table states what exists today.

**[Ver el tablero en vivo](https://nvasquezc.github.io/urban-sensor-data-platform/)**

[![Tablero: el peor día del modelo, el 17 de noviembre, sobre todos los días de la campaña](docs/figuras/03-tablero.png)](https://nvasquezc.github.io/urban-sensor-data-platform/)

## Pregunta

**¿Cuánto mejora un modelo el pronóstico de temperatura a 24 h frente a repetir lo
observado, y con cuánta confianza se puede afirmar con los datos de un solo nodo?**

## Arquitectura

![Los sensores y el ESP8266 envían a Firebase; la plataforma controla la calidad, guarda en PostgreSQL, pronostica y evalúa. Sirve una API y un tablero](docs/figuras/02-arquitectura.svg)

## Estado

| Etapa | Entregable | Estado |
|---|---|---|
| 0 | Entorno reproducible, CI y protocolo de evaluación en borrador | listo |
| 1 | Modelo relacional en PostgreSQL y carga con control de calidad | listo |
| 2 | Líneas base y validación con origen móvil | listo |
| 3 | Modelos de pronóstico con intervalos de predicción | listo |
| 4 | API y tablero | listo |
| 5 | Tablero publicado en internet | listo |
| 6 | Evaluación con el conjunto de prueba | pendiente |

## Resultados en desarrollo

**El modelo reduce el error un 7.9 % frente a la mejor línea base**, con un intervalo
de confianza del 95 % de [1.6 %, 13.5 %].

| Pronóstico | MAE | Reducción lograda por el modelo (IC 95 %) |
|---|---|---|
| Persistencia diaria: igual que ayer a esta hora | 0.910 °C | 16.2 % [4.2, 25.5] |
| Climatología: promedio de esa hora en los días previos | 0.828 °C | 7.9 % [1.6, 13.5] |
| **Modelo: climatología + φ · desvío de ayer** | **0.763 °C** | — |

1 359 horas en 60 días, hasta el 14 de diciembre de 2026. Cada día se pronostica solo
con días anteriores. La persistencia de la última hora queda descartada: su MAE es de
1.756 °C, medido sobre 1 962 horas.

- **Qué aprendió.** φ = 0.37: algo más de un tercio de lo que un día se aparta de lo
  normal pasa al siguiente.
- **Dónde falla.** Entre las 10 y las 14 h el error de las líneas base es más de 1.5
  veces el del resto del día.
- **Qué falta para confirmarlo.** El conjunto de prueba sigue sin usarse. Con 60 días,
  el intervalo puede ser algo más estrecho de lo debido.

### Rangos de predicción

Cada pronóstico lleva un margen calculado con los errores de días anteriores
(predicción conforme), con un objetivo de cobertura del 95 %.

| Método | Cobertura 10 a 14 h | Cobertura resto del día | Margen medio | Decisión |
|---|---|---|---|---|
| Un margen único | 84.0 % | 97.4 % | ±2.07 °C | rechazado |
| **Un margen por hora** | **97.3 %** | **96.1 %** | ±2.07 °C | **aceptado** |

879 horas en 40 días de desarrollo. El margen único acierta el 94.5 % en promedio y
parece correcto, pero falla al mediodía. Con el mismo ancho medio, el margen por hora
lo reparte donde hace falta: ±3.06 °C de 10 a 14 h y ±1.81 °C en el resto.

## Los datos

Provienen de [Urban Environmental Station](https://github.com/nvasquezc/urban-environmental-station)
([DOI 10.5281/zenodo.22740967](https://doi.org/10.5281/zenodo.22740967)), una estación
de diseño propio que registra temperatura, humedad relativa y presión cada 5 minutos.

![Descomposición de la señal de temperatura](docs/figuras/01-descomposicion.png)

| Característica | Valor | Qué exige del análisis |
|---|---|---|
| Registros válidos | 23 658 de 23 717 en 85.1 días | Trazar cada descarte a su causa |
| Completitud | 96.5 %, con 10 interrupciones | No rellenar huecos en silencio |
| Varianza explicada por el ciclo diurno | 72.4 % | Superar al ciclo, no redescubrirlo |
| Autocorrelación de primer orden | 0.998 | Validación temporal, nunca aleatoria |
| Tamaño efectivo de muestra | 119 | Modelos simples e intervalos honestos |

Corte al 9 de diciembre de 2026. Figura y cifras:
[resultados de la campaña](https://github.com/nvasquezc/urban-environmental-station/blob/main/docs/07-resultados-campania.md).

**La última fila condiciona el proyecto.** Los 23 658 registros aportan, para estimar
la tendencia, la información de unas 119 observaciones independientes. Un modelo
complejo puede memorizar esta serie con facilidad; demostrar que generaliza es lo difícil.

## Método

1. **Control de calidad.** Los registros rechazados se marcan y se conservan.
2. **Partición temporal.** Desarrollo hasta el 14 de diciembre de 2026; prueba con
   datos medidos después.
3. **Líneas base primero.** Persistencia, persistencia diaria y climatología horaria.
4. **Validación con origen móvil.** Cada pronóstico usa solo su pasado.
5. **Incertidumbre.** Intervalos de predicción, evaluados por cobertura y ancho.
6. **Decisión.** Un modelo se acepta solo si mejora a la mejor línea base con un
   intervalo de confianza que excluye el cero.

Las reglas se fijan antes de entrenar: [protocolo de evaluación](docs/01-protocolo-evaluacion.md).

## Reproducir

Requiere [uv](https://docs.astral.sh/uv/), que instala Python y las versiones exactas
de `uv.lock`.

```bash
git clone https://github.com/nvasquezc/urban-sensor-data-platform.git
cd urban-sensor-data-platform
uv sync
uv run pytest
```

Los datos crudos no se publican, porque pueden revelar la ubicación del nodo. Las medias
horarias que usa el tablero están en [historial.json](docs/historial.json).

## Estructura

```
src/usdp/        paquete de Python
tests/           pruebas automatizadas
db/              esquema y consultas SQL
notebooks/       exploración
data/            datos locales, fuera del control de versiones
docs/            visión, protocolo de evaluación y figuras
```

## Limitaciones

- Un solo nodo y sin calibrar: los resultados describen este sensor, no la ciudad.
- El sitio de instalación no está documentado. La media de 20.0 °C a las 6 a. m. es alta
  para el aire libre en Bogotá: no debe leerse como temperatura exterior.
- Unos tres meses de datos: no hay ciclo anual ni variación entre años.
- Las interrupciones se atribuyen a cortes de energía por inferencia, no por medición.

## Documentación

- [Visión y alcance](docs/00-vision-y-alcance.md)
- [Protocolo de evaluación](docs/01-protocolo-evaluacion.md)
- [Guía de contribución](CONTRIBUTING.md)
- [Registro de cambios](CHANGELOG.md)

## Autor

**Néstor Oswaldo Vásquez Castro** · Ingeniero electrónico y científico de datos para
sistemas físicos
[ORCID](https://orcid.org/0009-0003-6483-790X) ·
[LinkedIn](https://www.linkedin.com/in/novc) ·
[Jitter Ingeniería](https://jitteringenieria.com) · Bogotá, Colombia

Código bajo [Apache-2.0](LICENSE). Para citar, ver [CITATION.cff](CITATION.cff).
