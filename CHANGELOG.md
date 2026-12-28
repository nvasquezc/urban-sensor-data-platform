# Registro de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y
versionado [SemVer](https://semver.org/lang/es/).

## [No publicado]

### Agregado
- Estructura del proyecto, entorno reproducible con uv e integración continua.
- Visión y alcance, y protocolo de evaluación (borrador) anterior a los modelos.
- Esquema PostgreSQL, carga repetible con control de calidad y vista horaria.
- Tres líneas base a 24 h y primer modelo: climatología con persistencia amortiguada.
- Intervalo de confianza de la destreza con remuestreo por bloques de días.
- Prueba automática de que el modelo no usa información del futuro.
- Rangos de predicción del 95 % por hora, con criterio de cobertura por franja.
- API con el pronóstico del día siguiente y su rango del 95 %.
- Tablero interactivo: campaña completa, explorador de días y diagnóstico del modelo.
- Tablero publicado como sitio estático en GitHub Pages.
