# Prompt 07. Pruebas de interfaz con Playwright

**Fecha:** 14/12/2026

**Herramienta y modelo:** Claude Code (extensión de VS Code), `claude-sonnet-5-5`, con modo plan.

## Prompt exacto

```text
Sigue las reglas de @CLAUDE.md y la sección 5 de @docs/pruebas/plan-pruebas.md
(pruebas de interfaz). Revisa @tests/conftest.py, @templates/index.html,
@templates/form.html y @templates/base.html.

Mantenimiento: en docs/pruebas/prompts/prompt-06.md pon el commit real
(git log -1) y marca la decisión como confirmada por mí.

Objetivo: pruebas de interfaz con pytest-playwright (marcador e2e).

tests/e2e/conftest.py:
- Un servidor real: uvicorn.Server en un hilo del mismo proceso, en un puerto
  libre, sobre una BD SQLite en fichero temporal, con get_db sustituido y
  main.engine parcheado para no crear taskflow.db. Arranca una vez por
  sesión de tests (o por módulo) y espera a que responda antes de usarlo.
  Como monkeypatch es de scope function, usa pytest.MonkeyPatch.context()
  o equivalente para los parches de mayor scope, y deshazlos al final.
- Fixture base_url (la que usa pytest-playwright) apuntando a ese servidor.
- Cada test empieza con la BD vacía, y una fixture para crear tareas de
  partida directamente en esa BD.

tests/e2e/test_ui.py (RF-01, RF-04, RF-05, RF-06, RF-07, RNF-02, RNF-03):
- Crear una tarea rellenando el formulario: vuelve al listado con la alerta
  «Tarea creada» y la tarea visible.
- Error de validación visible: el campo título tiene "required", así que
  envía un título de solo espacios y comprueba el mensaje del servidor.
- Modal de borrado: al pulsar Eliminar se abre; «Cancelar» lo cierra y la
  tarea sigue; al confirmar, la tarea desaparece y sale la alerta.
- Completar y reabrir una tarea con su botón.
- Filtro por prioridad desde el formulario de filtros.
- Una tarea vencida se ve con la fila resaltada.
- Viewport móvil (390x844): el listado no tiene scroll horizontal
  (scrollWidth <= clientWidth) y la barra de navegación se muestra.
Usa localizadores por rol o texto (get_by_role, get_by_label) y las
aserciones expect() de Playwright, sin sleeps fijos.

Restricciones: docstring con el requisito en cada test; no toques el código
de la app. Bootstrap se carga por CDN, así que estos tests necesitan
internet: indícalo en el docstring del módulo.

Terminado cuando: "python -m pytest -m e2e -v" pase todo (en headless),
"python -m pytest -v -rxX" siga en verde con toda la suite, no se cree
taskflow.db, y me digas el comando para verlos en un navegador visible
(--headed --slowmo).

Al final, redacta docs/pruebas/prompts/prompt-07.md con la misma plantilla y
proponme el commit.
```

## Resumen de la respuesta

- Planificó antes de actuar y aprobé el plan.
- Mantenimiento: puso el commit `78b9085` en el prompt 06 y marcó la decisión como confirmada.
- Creó `tests/e2e/conftest.py` y `tests/e2e/test_ui.py` (8 tests). No modificó la app.
- El servidor es de sesión, porque la fixture `browser_context_args` de pytest-playwright, también de sesión, depende de `base_url`. Cada test vuelve a instalar la base de datos de pruebas, ya que la fixture `client` vacía `dependency_overrides`. La fixture `make_task` de `tests/conftest.py` se reutiliza sustituyendo `test_engine`.
- El scroll horizontal en móvil se mide sobre el documento (390 px de 390 px, sin desbordamiento). La tabla sí se desplaza dentro de `.table-responsive` (660 px en un hueco de 366 px): para ver las últimas columnas, entre ellas las acciones, hay que arrastrarla.
- Verificación: `python -m pytest -m e2e -v` da 8 passed; `python -m pytest -v -rxX` da 221 passed y 9 xfailed. Una ejecución con integración y e2e intercalados también pasa. No se crea `taskflow.db`.
- Para ver los tests en un navegador visible: `python -m pytest -m e2e -v --headed --slowmo 500`.

## Resultado

- **¿Funcionó a la primera?:** sí. Los 8 tests pasaron en la primera ejecución.
- **Iteraciones automáticas:** ninguna.
- **Cambios que rechacé y motivo:** ninguno.
- **Commit:** pendiente. Mensaje propuesto: `test: añadir pruebas de interfaz e2e con Playwright (prompt-07)`.
- **Decisión (propuesta, pendiente de confirmar):** aceptar las pruebas y dejar el desplazamiento de la tabla en móvil como comportamiento esperado de `.table-responsive`.
