# Prompt 02. Fixtures base y test de humo

**Fecha:** 13/12/2026

**Herramienta y modelo:** Claude Code (app de escritorio, pestaña Code), `claude-sonnet-5-5`, con modo plan.

## Prompt exacto

```text
Sigue las reglas de @CLAUDE.md y la sección 5 de @docs/pruebas/plan-pruebas.md.

Antes de nada, tareas de mantenimiento (sin tocar la app):
- En docs/pruebas/prompts/prompt-00.md y prompt-01.md marca la decisión como
  confirmada por mí y pon los commits reales: d132067 y 48032f9.
- Actualiza CLAUDE.md: tests/ ya existe con requirements-dev.txt, pytest.ini
  y .coveragerc; en este equipo se usa Python 3.13 (py -3.13).
- Añade .claude/settings.local.json a .gitignore.

Objetivo: crea tests/conftest.py con las fixtures base y un test de humo.
Fixtures:
- test_engine: SQLite en memoria con StaticPool y check_same_thread=False;
  tablas creadas al inicio y borradas al final de cada test (scope function).
- db_session: sesión sobre test_engine que se cierra al terminar.
- client: parchea main.engine con monkeypatch, sustituye get_db con
  app.dependency_overrides, usa "with TestClient(app)" y limpia los
  overrides al terminar.
- make_task: factoría que crea y guarda una Task con valores por defecto
  válidos, admite sobrescribir cualquier campo por kwargs y devuelve la tarea.
- fixed_today: sustituye main.date por una subclase de date cuyo today()
  devuelve una fecha fija que el test pueda elegir.
Docstring en español en cada fixture.

Test de humo: tests/integration/test_smoke.py con 3 tests marcados
integration: GET / con BD vacía devuelve 200; una tarea creada con make_task
aparece en el listado; GET /static/css/styles.css devuelve 200. Cada test con
docstring que cite el requisito (RNF-01, RF-02).

Restricciones: no toques el código de la app. Si algo de la estrategia del
plan no funciona en la práctica, explícamelo antes de cambiar de enfoque.

Terminado cuando: "python -m pytest -v" pase los 3 tests, no se cree
taskflow.db en la raíz (compruébalo) y me enseñes la salida.

Al final, redacta docs/pruebas/prompts/prompt-02.md con la misma plantilla
y proponme el mensaje de commit.
```

## Resumen de la respuesta

- Planificó antes de actuar y revisó la app, la configuración de pytest y el entorno.
- Mantenimiento: confirmó las decisiones de los prompts 00 y 01, puso el commit `48032f9` en el 01 (el 00 ya tenía `d132067`), actualizó `CLAUDE.md` y añadió `.claude/settings.local.json` a `.gitignore`.
- Creó `tests/conftest.py` (`test_engine`, `db_session`, `client`, `make_task`, `fixed_today`) y `tests/integration/test_smoke.py` con 3 tests. No modificó la app.
- `client` abre una sesión nueva por petición, como en producción; tras modificar datos por HTTP hay que refrescar los objetos de `db_session`.
- Verificación: `python -m pytest -v` da 3 passed y `taskflow.db` no existe ni antes ni después. `fixed_today` se comprobó con un test temporal fuera del repositorio.
- La estrategia de la sección 5 funcionó sin cambios. Queda el aviso de Starlette sobre `httpx`, ya anotado en el prompt 01.

## Resultado

- **¿Funcionó a la primera?:** sí. El plan se aprobó sin cambios y los tests pasaron en la primera ejecución.
- **Iteraciones automáticas:** ninguna sobre el código. Durante la planificación, un comando de exploración terminó con código 1 sin afectar al resultado.
- **Cambios que rechacé y motivo:** ninguno.
- **Commit:** pendiente. Mensaje propuesto: `test: añadir fixtures base y test de humo (prompt-02)`.
- **Decisión (propuesta, pendiente de confirmar):** aceptar las fixtures y pasar a escribir las pruebas unitarias.
