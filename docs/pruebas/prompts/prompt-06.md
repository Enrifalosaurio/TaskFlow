# Prompt 06. Pruebas de integración de las rutas de lectura y de la persistencia

**Fecha:** 14/12/2026

**Herramienta y modelo:** Claude Code (extensión de VS Code), `claude-sonnet-5-5`, con modo plan.

## Prompt exacto

```text
Sigue las reglas de @CLAUDE.md y las secciones 5 y 6 de
@docs/pruebas/plan-pruebas.md. Usa las fixtures de @tests/conftest.py y
@tests/integration/conftest.py.

Mantenimiento: en docs/pruebas/prompts/prompt-05.md pon el commit real
(git log -1) y marca la decisión como confirmada por mí.

Objetivo: pruebas de integración (marcador integration) de las rutas de
lectura de @main.py y de la persistencia.

tests/integration/test_listing.py (RF-02, RF-06, RF-07, RF-09, RF-10, RNF-02):
- Orden de las tareas en el HTML; filtros por query string (solos y
  combinados) y búsqueda q.
- Filtros inválidos en / y en /export.csv: 422 con error.html y el mensaje.
- RF-07 con fixed_today: ayer -> table-danger y «Vencida»; hoy y hoy+2 ->
  table-warning y «Vence pronto»; hoy+3 sin resaltar; completada o sin fecha
  nunca se resaltan.
- ?msg= se muestra en la alerta, y un valor con una etiqueta script sale
  escapado (posible defecto 6: documenta la suplantación del mensaje en el
  docstring).

tests/integration/test_export_stats.py (RF-11, RF-12):
- CSV: Content-Type, Content-Disposition con la fecha de fixed_today, BOM,
  separador ";", cabecera, «Sí»/«No», respeta los filtros, y una descripción
  con ";", comillas y salto de línea sale bien entrecomillada (léelo con el
  módulo csv). Posible defecto 5: un título "=1+1" debería neutralizarse
  -> xfail(strict=True).
- Estadísticas: con 0 tareas (porcentaje 0, sin error) y con datos conocidos
  (recuentos por prioridad y categoría, vencidas con fixed_today, porcentaje
  33.3 con 1 de 3 completadas).

tests/integration/test_persistence.py (RF-08):
- Con una BD en fichero en tmp_path: crear una tarea por HTTP, cerrar y
  descartar el engine, abrir otro sobre el mismo fichero y comprobar que la
  tarea sigue ahí.

Posible defecto 8 (fechas pasadas aceptadas): un test que documente que se
acepta y que el docstring explique que los requisitos no lo prohíben.

Restricciones: docstring con el requisito en cada test; parametrize con ids
legibles; no toques el código de la app.

Terminado cuando: "python -m pytest -v -rxX" pase todo,
"python -m pytest --cov --cov-report=term-missing" muestre la cobertura y
no se cree taskflow.db. Enséñame ambos resúmenes y las líneas que quedan
sin cubrir.

Al final, redacta docs/pruebas/prompts/prompt-06.md con la misma plantilla y
proponme el commit.
```

## Resumen de la respuesta

- Planificó antes de actuar y aprobé el plan.
- Mantenimiento: puso el commit `c7ec5c6` en el prompt 05 y marcó la decisión como confirmada.
- Creó `tests/integration/test_listing.py`, `tests/integration/test_export_stats.py` y `tests/integration/test_persistence.py` (47 tests). No modificó la app.
- El prompt no asignaba fichero al test del defecto 8; quedó en `test_listing.py`. Las fechas pasadas se aceptan y la tarea aparece como «Vencida».
- El defecto 5 (fórmulas en el CSV) queda confirmado contra la app, como `xfail` estricto. Con `--runxfail` se comprobó que falla por el motivo esperado (el título se exporta empezando por `=`).
- Sobre el defecto 6, `?msg=` sale escapado (no hay XSS), pero admite cualquier texto: la suplantación del mensaje queda documentada en el docstring.
- Verificación: `python -m pytest -v -rxX` da 213 passed y 9 xfailed. Cobertura total (líneas y ramas) 99 %; `main.py` pasa del 80 % al 99 %; el resto, 100 %. No se crea `taskflow.db`.
- Sin cubrir en `main.py`: ninguna línea. Quedan dos ramas parciales (333->330 y 416->413) que no se pueden alcanzar desde las rutas: un segundo error del mismo campo o de un campo desconocido.

## Resultado

- **¿Funcionó a la primera?:** sí. Los tests dieron el resultado esperado en la primera ejecución.
- **Iteraciones automáticas:** ninguna.
- **Cambios que rechacé y motivo:** ninguno.
- **Commit:** pendiente. Mensaje propuesto: `test: añadir pruebas de integración de listado, exportación, estadísticas y persistencia (prompt-06)`.
- **Decisión (propuesta, pendiente de confirmar):** aceptar las pruebas, dejar el defecto 5 sin corregir y seguir con las pruebas de interfaz (e2e) con Playwright.
