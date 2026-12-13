# Prompt 04. Pruebas de filtros, modelos, get_db y consultas

**Fecha:** 14/12/2026

**Herramienta y modelo:** Claude Code (extensión de VS Code), `claude-sonnet-5-5`, con modo plan.

## Prompt exacto

```text
Sigue las reglas de @CLAUDE.md y las secciones 5 y 6 de
@docs/pruebas/plan-pruebas.md. Usa las fixtures de @tests/conftest.py.

Mantenimiento: en docs/pruebas/prompts/prompt-03.md pon el commit real
(git log -1) y marca la decisión como confirmada por mí.

Objetivo 1, pruebas unitarias (marcador unit):
- tests/unit/test_filters.py para main.filter_validation_message: valores
  válidos y vacíos de status, priority y category (devuelve None); cada uno
  inválido por separado, con mayúsculas distintas ("ALL", "Alta",
  "personal"), y los tres inválidos a la vez (un único mensaje con los tres
  textos, en ese orden).
- tests/unit/test_models.py: valores de los enums Priority y Category, y
  valores por defecto de Task al guardarla (prioridad media, categoría
  Personal, no completada, created_at relleno) usando db_session.
- tests/unit/test_database.py: database.get_db entrega una Session y la
  cierra al terminar el generador, sin crear taskflow.db.

Objetivo 2, pruebas de consulta (marcador integration):
- tests/integration/test_queries.py para main.get_filtered_tasks con
  db_session y make_task: orden por fecha con las nulas al final y desempate
  por id; cada filtro (status, priority, category) y filtros combinados;
  status "" equivale a all; búsqueda en título y en descripción, sin
  distinguir mayúsculas en ASCII; q con solo espacios no filtra.
- Posibles defectos 1 y 2 del plan (búsqueda con tildes "TÍTULO" y comodines
  "%" y "_"): escribe un test por defecto que exprese el comportamiento
  CORRECTO esperado y márcalo con pytest.mark.xfail(strict=True,
  reason="Defecto N: ..."). No corrijas main.py.

Restricciones: docstring de una línea con el requisito (RF-02, RF-06, RF-08,
RF-09, RF-10, RNF-02) en cada test; parametrize con ids legibles; no toques
el código de la app.

Terminado cuando: "python -m pytest -v -rxX" pase todo (los xfail cuentan
como esperados), "python -m pytest --cov --cov-report=term-missing" muestre
la cobertura de los cuatro módulos y no se cree taskflow.db. Enséñame el
resumen de ambas salidas y qué líneas de main.py quedan sin cubrir.

Al final, redacta docs/pruebas/prompts/prompt-04.md con la misma plantilla y
proponme el commit.
```

## Resumen de la respuesta

- Planificó antes de actuar. Al planificar vio que el trabajo del prompt 03 aún no tenía commit y lo preguntó; respondí que ya estaba confirmado y comprobó que era `6850bb2`.
- Mantenimiento: puso ese commit en el prompt 03 y marcó la decisión como confirmada.
- Creó `tests/unit/test_filters.py`, `tests/unit/test_models.py`, `tests/unit/test_database.py` y `tests/integration/test_queries.py` (41 tests). No modificó la app.
- Los defectos 1 (tildes) y 2 (comodines) quedan confirmados contra la app, como `xfail` estrictos. Se añadió `raises=AssertionError` para que un error distinto no cuente como fallo esperado.
- Verificación: `python -m pytest -v -rxX` da 133 passed y 3 xfailed. Cobertura de líneas y ramas: `database.py`, `models.py` y `schemas.py` al 100 %; `main.py` al 47 %; total 69 %. No se crea `taskflow.db`.
- Sin cubrir en `main.py`: las páginas de error, las rutas (exportación, estadísticas, crear, editar, eliminar y completar) y, en el listado, el filtro inválido y el resaltado de vencidas y próximas.

## Resultado

- **¿Funcionó a la primera?:** sí. El plan se aprobó sin cambios y los tests dieron el resultado esperado en la primera ejecución.
- **Iteraciones automáticas:** ninguna.
- **Cambios que rechacé y motivo:** ninguno.
- **Commit:** pendiente. Mensaje propuesto: `test: añadir pruebas de filtros, modelos, get_db y consultas (prompt-04)`.
- **Decisión (propuesta, pendiente de confirmar):** aceptar las pruebas, dejar los defectos 1 y 2 sin corregir y seguir con las pruebas de integración de las rutas.
