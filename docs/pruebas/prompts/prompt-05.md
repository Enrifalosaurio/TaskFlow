# Prompt 05. Pruebas de integración de las rutas de escritura

**Fecha:** 14/12/2026

**Herramienta y modelo:** Claude Code (extensión de VS Code), `claude-sonnet-5-5`, con modo plan.

## Prompt exacto

```text
Sigue las reglas de @CLAUDE.md y las secciones 5 y 6 de
@docs/pruebas/plan-pruebas.md. Usa las fixtures de @tests/conftest.py.

Mantenimiento: en docs/pruebas/prompts/prompt-04.md pon el commit real
(git log -1) y marca la decisión como confirmada por mí.

Objetivo: pruebas de integración (marcador integration) de las rutas de
escritura de @main.py, con client, make_task y db_session.

tests/integration/test_create_edit.py (RF-01, RF-03, RF-10, RNF-02):
- GET /tasks/new y GET /tasks/{id}/edit devuelven 200 con el formulario
  (en edit, con los valores actuales de la tarea).
- POST válido en crear y editar: 303, Location "/?msg=...", y la tarea
  guardada (o modificada, con el mismo id) en la BD.
- POST inválido: 422, el mensaje en español en el HTML, los valores
  enviados se conservan en el formulario y la BD no cambia. Incluye título
  vacío enviado por formulario (comprueba qué mensaje sale realmente, ver
  sección 5 del plan), fecha inválida, y prioridad o categoría ausentes.
- Id inexistente en GET y POST de edit: 404 con la página de error; en POST
  de edit con datos inválidos sobre id inexistente gana el 404.

tests/integration/test_delete_toggle.py (RF-04, RF-05):
- Borrar: 303 con su msg y la tarea ya no existe; id inexistente, 404;
  GET /tasks/{id}/delete, 405.
- Toggle: alterna completada/pendiente con el mensaje correcto en Location;
  dos toggles vuelven al estado original; id inexistente, 404.

Posibles defectos 3 y 4 del plan, con xfail(strict=True) que exprese el
comportamiento correcto (404 con error.html), sin corregir la app:
- Id enorme (99999999999999999999) en edit, delete y toggle. Ojo: TestClient
  relanza por defecto las excepciones del servidor; usa un cliente con
  raise_server_exceptions=False para que el fallo sea una aserción sobre el
  500 y no una excepción.
- Id no numérico (/tasks/abc/edit) devuelve JSON en lugar de error.html.

Restricciones: docstring con el requisito en cada test; parametrize con ids
legibles; tras peticiones HTTP, refresca o vuelve a consultar con db_session
antes de comprobar la BD; no toques el código de la app.

Terminado cuando: "python -m pytest -v -rxX" pase todo y
"python -m pytest --cov --cov-report=term-missing" muestre la nueva
cobertura de main.py y qué líneas quedan sin cubrir. Enséñame ambos
resúmenes.

Al final, redacta docs/pruebas/prompts/prompt-05.md con la misma plantilla y
proponme el commit.
```

## Resumen de la respuesta

- Planificó antes de actuar y aprobé el plan.
- Mantenimiento: puso el commit `a03226a` en el prompt 04 y marcó la decisión como confirmada.
- Creó `tests/integration/test_create_edit.py`, `tests/integration/test_delete_toggle.py` y `tests/integration/conftest.py`, con la fixture `lenient_client` (39 tests). No modificó la app.
- Un título vacío enviado por formulario muestra «El título es obligatorio.»; el mensaje «El título no puede estar vacío.» solo sale con un título de solo espacios, como preveía la sección 5 del plan.
- Los defectos 3 (error 500 con ids enormes) y 4 (JSON con ids no numéricos) quedan confirmados contra la app, como `xfail` estrictos. Con `--runxfail` se comprobó que fallan por el motivo esperado (500 y 422).
- Observación fuera del plan: si falta la prioridad o la categoría, el formulario se repinta sin opción marcada y el navegador mostraría la primera («Alta» o «Universidad»). Solo se llega con una petición manipulada.
- Verificación: `python -m pytest -v -rxX` da 167 passed y 8 xfailed. Cobertura total (líneas y ramas) 88 %; `main.py` pasa del 47 % al 80 %; el resto, 100 %. No se crea `taskflow.db`.
- Sin cubrir en `main.py`: la página de filtros inválidos (línea 73) y su uso en el listado (141), el resaltado de vencidas y próximas (154-157), la exportación CSV (194-230) y las estadísticas (243-265). Quedan dos ramas parciales (333 y 416) que no se pueden alcanzar desde las rutas: un segundo error del mismo campo o de un campo desconocido.

## Resultado

- **¿Funcionó a la primera?:** sí. Los tests dieron el resultado esperado en la primera ejecución.
- **Iteraciones automáticas:** ninguna.
- **Cambios que rechacé y motivo:** ninguno.
- **Commit:** pendiente. Mensaje propuesto: `test: añadir pruebas de integración de crear, editar, eliminar y completar (prompt-05)`.
- **Decisión (propuesta, pendiente de confirmar):** aceptar las pruebas, dejar los defectos 3 y 4 sin corregir y seguir con las pruebas de integración del listado, el CSV y las estadísticas.
