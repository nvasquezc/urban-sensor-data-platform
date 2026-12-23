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

## Pregunta

**¿Cuánto mejora un modelo el pronóstico de temperatura a 24 h frente a repetir lo
observado, y con cuánta confianza se puede afirmar con los datos de un solo nodo?**

## Estado

| Etapa | Entregable | Estado |
|---|---|---|
| 0 | Entorno reproducible, CI y protocolo de evaluación en borrador | listo |
| 1 | Modelo relacional en PostgreSQL y carga con control de calidad | en curso |
| 2 | Líneas base y validación con origen móvil | pendiente |
| 3 | Modelos de pronóstico con intervalos de predicción | pendiente |
| 4 | API, tablero y despliegue | pendiente |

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

## Arquitectura prevista

```mermaid
flowchart LR
    A[Estación<br/>ESP8266] --> B[(Firebase)]
    B --> C[Parquet]
    C --> D[Control<br/>de calidad]
    D --> E[(PostgreSQL)]
    E --> F[Pronóstico]
    F --> G[API]
    G --> H[Tablero]
```

El tramo hasta Parquet ya opera en el repositorio de la estación. El resto se
construye aquí.

## Reproducir

Requiere [uv](https://docs.astral.sh/uv/), que instala Python y las versiones exactas
de `uv.lock`.

```bash
git clone https://github.com/nvasquezc/urban-sensor-data-platform.git
cd urban-sensor-data-platform
uv sync
uv run pytest
```

Los datos crudos no se publican, porque pueden revelar la ubicación del nodo.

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
