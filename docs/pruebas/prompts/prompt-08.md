# Prompt 08. Revisión de la suite, trazabilidad y documentación

**Fecha:** 14/12/2026

**Herramienta y modelo:** Claude Code (extensión de VS Code), `claude-sonnet-5-5`, con modo plan.

## Prompt exacto

```text
Sigue las reglas de @CLAUDE.md. Contexto: @docs/pruebas/plan-pruebas.md y
todo tests/.

Mantenimiento: en docs/pruebas/prompts/prompt-07.md pon el commit real
(git log -1) y marca la decisión como confirmada por mí.

Objetivo 1, revisión crítica: revisa toda la suite como lo haría un revisor
exigente y busca tests duplicados o redundantes, aserciones débiles (que
pasarían aunque la app fallara), tests frágiles (dependientes del orden, de
la hora o de textos HTML demasiado concretos), fixtures mejorables, nombres o
docstrings poco claros, y huecos frente a las secciones 2 y 6 del plan.
Escribe el resultado en docs/pruebas/revision-suite.md: una tabla con
hallazgo, fichero/test, gravedad y propuesta. Antes de cambiar nada,
muéstramela y espera a que te diga cuáles aplicar.

Objetivo 2, tras mi respuesta: aplica las mejoras que acepte y anota en
revision-suite.md cuáles se aplicaron y cuáles no, con el motivo.

Objetivo 3: crea docs/pruebas/trazabilidad.md con una tabla requisito ->
ficheros de test -> número de tests -> nivel (unit/integration/e2e), para
RF-01..RF-12 y RNF-01..RNF-04, sacada de los docstrings reales (cuéntalos
con un script, no a mano). Añade otra tabla con los defectos 1-8 del plan:
estado (confirmado/descartado/documentado), test que lo prueba y marca xfail.

Restricciones: no toques el código de la app.

Terminado cuando: "python -m pytest -v -rxX" siga en verde (dime el nuevo
total) y "python -m pytest --cov --cov-report=term-missing" mantenga la
cobertura.

Al final, redacta docs/pruebas/prompts/prompt-08.md con la misma plantilla y
proponme el commit.
```

Durante la revisión del plan añadí:

```text
Add this to the plan:
Objetivo 4: añade al README.md una sección "Pruebas" (sin tocar el resto):
instalar requirements-dev.txt y "playwright install chromium"; ejecutar
toda la suite, por marcador (unit, integration, e2e) y la rápida sin e2e
(-m "not e2e"); cobertura en terminal y en HTML (htmlcov/); informe
pytest-html en reports/; ver los e2e en navegador visible (--headed
--slowmo 500); aviso de que los e2e necesitan internet por el CDN de
Bootstrap; resumen de resultados actuales (tests, xfail y cobertura) con
enlace a docs/pruebas/trazabilidad.md y a los defectos conocidos. Comandos
para PowerShell. Comprueba que cada comando del README funciona.
```

Tras ver la tabla de hallazgos respondí:

```text
Aplica todos menos H20. En H06, H07 y H17 los nuevos casos van con
xfail(strict=True) como el resto. Cuando acabes, ejecuta la suite completa
con cobertura, anota en revision-suite.md qué se aplicó y qué no (H20, con el
motivo) y sigue con la trazabilidad, el README y prompt-08.md.
```

## Resumen de la respuesta

- Planificó antes de actuar; pedí añadir el objetivo 4 y aprobé el plan.
- Mantenimiento: puso el commit `2f73583` en el prompt 07 y marcó la decisión como confirmada.
- Revisión: 21 hallazgos en `docs/pruebas/revision-suite.md`. Aplicó 20; H20 (orden y filtros repetidos en tres capas) se deja porque cada nivel prueba una capa distinta.
- Para comprobar los tests reforzados rompió a propósito una copia temporal de la app de siete formas distintas: las siete se detectaron.
- `docs/pruebas/trazabilidad.md` la genera `docs/pruebas/generar_trazabilidad.py` a partir de los docstrings y marcadores. El estado y la descripción de cada defecto están escritos en el script, que comprueba que las marcas `xfail` cuadren con ellos. Todos los requisitos tienen tests salvo RNF-04, que se revisa a mano. Hay 5 defectos confirmados (1 a 5) y 3 documentados (6 a 8); ninguno descartado.
- Sección «Pruebas» en el README. Todos sus comandos se ejecutaron en PowerShell; la instalación se probó además en un entorno virtual nuevo (el navegador Chromium ya estaba descargado en el equipo).
- No modificó el código de la app.
- Verificación: `python -m pytest -v -rxX` da 229 passed y 15 xfailed (antes, 221 y 9). La cobertura total se mantiene en el 99 %. No se crea `taskflow.db`.

## Resultado

- **¿Funcionó a la primera?:** sí. La suite pasó en la primera ejecución tras aplicar los cambios.
- **Iteraciones automáticas:** ninguna.
- **Cambios que rechacé y motivo:** H20, porque cada nivel cubre una capa distinta.
- **Commit:** pendiente. Mensaje propuesto: `test: revisar la suite, añadir trazabilidad y documentar las pruebas (prompt-08)`.
- **Decisión (propuesta, pendiente de confirmar):** aceptar los cambios y dejar los defectos 1 a 5 sin corregir, marcados como `xfail`.
