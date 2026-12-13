# Prompt 03. Pruebas unitarias de TaskCreate y TaskUpdate

**Fecha:** 14/12/2026

**Herramienta y modelo:** Claude Code (extensión de VS Code), `claude-sonnet-5-5`, con modo plan.

## Prompt exacto

```text
Sigue las reglas de @CLAUDE.md y la sección 6 de @docs/pruebas/plan-pruebas.md.

Mantenimiento: en docs/pruebas/prompts/prompt-02.md pon el commit real
(git log -1) y marca la decisión como confirmada por mí.

Objetivo: crea tests/unit/test_schemas.py con pruebas unitarias de TaskCreate
y TaskUpdate (@schemas.py, @models.py). Casos obligatorios:
- Título: ausente, None, "", "   ", no texto (123), con espacios alrededor
  (se recorta), 200 caracteres (válido) y 201 (inválido), y 200 caracteres
  más espacios alrededor (válido tras recortar).
- Prioridad y categoría: cada valor válido, valor inválido, mayúsculas
  distintas ("Alta", "personal"), None, y el valor por defecto si no se pasan.
- Fecha: "2026-12-31" válida, objeto date, objeto datetime (se queda la
  fecha), "" y None -> None; inválidas "2026-02-30", "31/12/2026", "2026-1-5"
  y "20261231".
- Descripción: texto, "" -> None, None, no texto; y documenta con un test que
  "   " se guarda tal cual (posible defecto 7 del plan).
- Errores combinados: sin título y con fecha inválida, solo aparece el error
  del título.
- TaskUpdate se comporta igual que TaskCreate (parametriza por la clase).
En cada error, comprueba el mensaje en español exacto de schemas.py.

Restricciones: pytestmark = pytest.mark.unit; ni base de datos ni cliente
HTTP; usa pytest.mark.parametrize con ids legibles; docstring de una línea
con el requisito (RF-01, RF-03, RF-10, RNF-02). No modifiques schemas.py: si
un test revela un comportamiento raro, detente y explícamelo.

Terminado cuando: "python -m pytest tests/unit -v" pase entero, y
"python -m pytest tests/unit --cov=schemas --cov-report=term-missing"
muestre la cobertura de schemas.py (objetivo 100 %). Enséñame ambas salidas.

Al final, redacta docs/pruebas/prompts/prompt-03.md con la misma plantilla y
proponme el commit.
```

## Resumen de la respuesta

- Planificó antes de actuar y probó los casos contra `schemas.py` sin escribir ficheros.
- Avisó en el plan de un matiz en los errores combinados: con el título ausente o `None` solo aparece su error, pero con `""` o `"   "` aparecen el del título y el de la fecha. Lo trató como comportamiento esperado y se probaron los dos casos.
- Mantenimiento: puso el commit `b65d824` en el prompt 02 y marcó la decisión como confirmada.
- Creó `tests/unit/test_schemas.py`; cada test se ejecuta con `TaskCreate` y `TaskUpdate`. No modificó la app.
- Añadió `123` en prioridad, categoría y fecha para cubrir las ramas de «no es texto».
- El test de la descripción `"   "` documenta el posible defecto 7: se guarda tal cual.
- Verificación: `python -m pytest tests/unit -v` da 92 passed; la cobertura de `schemas.py` es del 100 % en líneas (87/87) y ramas (30/30); la suite completa da 95 passed y no se crea `taskflow.db`.

## Resultado

- **¿Funcionó a la primera?:** sí. El plan se aprobó sin cambios y los tests pasaron en la primera ejecución.
- **Iteraciones automáticas:** ninguna.
- **Cambios que rechacé y motivo:** ninguno.
- **Commit:** pendiente. Mensaje propuesto: `test: añadir pruebas unitarias de TaskCreate y TaskUpdate (prompt-03)`.
- **Decisión (propuesta, pendiente de confirmar):** aceptar las pruebas de los schemas y seguir con el resto de pruebas unitarias (`filter_validation_message`, `models.py` y `get_db`).
