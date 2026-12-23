# Guía de contribución

## Ramas

- `main`: siempre pasa la integración continua.
- `feature/*`, `fix/*`, `docs/*`: trabajo puntual; se integra por pull request.

## Commits

Formato [Conventional Commits](https://www.conventionalcommits.org/es/). Ámbitos:
`db`, `pipeline`, `modelos`, `api`, `docs`, `ci`.

```
feat(db): agregar tabla de mediciones
docs(evaluacion): fijar el horizonte de pronóstico
```

## Entorno

```bash
uv sync                        # crea .venv con las versiones de uv.lock
uv run pre-commit install      # controles automáticos en cada commit
```

Antes de abrir un pull request:

```bash
uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest
```

## Reglas del proyecto

1. **Nunca** versionar datos crudos ni credenciales. Los registros pueden incluir la
   posición GPS del nodo.
2. Los datos crudos no se editan. Toda corrección vive en código.
3. Ningún modelo se reporta sin su comparación con las líneas base.
4. El conjunto de prueba se usa una sola vez, al final. Ver
   [protocolo de evaluación](docs/01-protocolo-evaluacion.md).
5. Las cifras de la documentación se generan con código o citan su fuente.
