# Prompt 09. Documentación final

**Fecha:** 14/12/2026

**Herramienta y modelo:** Claude Code (extensión de VS Code), `claude-sonnet-5-5`, con modo plan.

## Prompt exacto

```text
Sigue las reglas de @CLAUDE.md. Tareas finales de documentación, sin tocar
la app ni los tests:
1. En docs/pruebas/prompts/prompt-08.md pon el commit real 46c99ea y marca
   la decisión como confirmada por mí.
2. En @README.md, actualiza "Estructura del proyecto" para incluir tests/
   (unit, integration, e2e, conftest), docs/pruebas/ (plan, revisión,
   trazabilidad, script, prompts, transcripciones), CLAUDE.md,
   requirements-dev.txt, pytest.ini y .coveragerc, con un comentario por
   línea como el resto.
3. En "Generación del código", añade que la aplicación (actividad 1) se
   generó con GitHub Copilot Chat en modo Ask y que la batería de pruebas
   (actividad 2) se generó con Claude Code, con enlaces a docs/prompts/ y
   docs/pruebas/prompts/, y al tag v1.0-act1 como versión entregada de la
   actividad 1.
4. Redacta docs/pruebas/prompts/prompt-09.md con la misma plantilla
   (commit pendiente; ese campo lo dejo yo así).
Comprueba que "python -m pytest -q" sigue en verde.
```

## Resumen de la respuesta

- Planificó antes de actuar y aprobé el plan.
- En el prompt 08 puso el commit `46c99ea` y marcó la decisión como confirmada.
- README, «Estructura del proyecto»: añadió `tests/`, `docs/pruebas/`, `CLAUDE.md`, `requirements-dev.txt`, `pytest.ini` y `.coveragerc`, un fichero por línea. Omitió los `__init__.py`.
- README, «Generación del código»: sustituyó la frase que atribuía todo el código a Copilot por las dos actividades, con sus enlaces y el del tag `v1.0-act1`.
- No modificó la app ni los tests.
- Verificación: `python -m pytest -q` da 229 passed y 15 xfailed, con un aviso de obsolescencia de `httpx` en `starlette.testclient`. No se crea `taskflow.db`.

## Resultado

- **¿Funcionó a la primera?:** sí. La suite pasó en la primera ejecución.
- **Iteraciones automáticas:** ninguna.
- **Cambios que rechacé y motivo:** ninguno.
- **Commit:** pendiente. Mensaje propuesto: `test: documentar la batería de pruebas en el README (prompt-09)`.
- **Decisión (propuesta, pendiente de confirmar):** aceptar los cambios de documentación.
