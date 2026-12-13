# Prompt 01. Preparación del entorno de pruebas

**Fecha:** 13/12/2026

**Herramienta y modelo:** Claude Code (extensión de VS Code), `claude-sonnet-5-5`, con modo plan.

## Prompt exacto

El mensaje tenía dos bloques.

```text
Sigue las reglas de @CLAUDE.md y la estrategia de @docs/pruebas/plan-pruebas.md
(sección 5).

Objetivo: prepara el entorno de pruebas, sin escribir tests todavía.
1. Crea requirements-dev.txt que incluya "-r requirements.txt" y añada pytest,
   pytest-cov, httpx, pytest-playwright y pytest-html.
2. Instala esas dependencias en el .venv del proyecto y ejecuta
   "playwright install chromium". Después fija en requirements-dev.txt las
   versiones exactas que se hayan instalado.
3. Crea pytest.ini con testpaths = tests, pythonpath = ., los marcadores
   unit, integration y e2e registrados con su descripción, y --strict-markers.
   Configura la cobertura (.coveragerc o sección en pytest.ini) para medir
   main, schemas, models y database con ramas, excluyendo tests/ y .venv/.
4. Crea tests/__init__.py vacío y las carpetas tests/unit, tests/integration
   y tests/e2e (con su __init__.py).
5. Añade a .gitignore los artefactos nuevos que falten (informes de
   pytest-html, test-results/ de Playwright).

Restricciones: no toques el código de la app. Comandos para PowerShell.

Terminado cuando: "python -m pytest" se ejecute sin errores de configuración
(con "no tests ran") y "python -m pytest --markers" muestre los tres
marcadores. Enséñame la salida de ambos.
```

```text
Al final, redacta también docs/pruebas/prompts/prompt-00.md y prompt-01.md con
esta plantilla: título, fecha, herramienta y modelo, prompt exacto, resumen de
la respuesta, ¿funcionó a la primera?, iteraciones automáticas, cambios que
rechacé y motivo, commit, decisión. La 00 corresponde a la sesión piloto
(/init y plan de pruebas): usa @docs/pruebas/transcripciones/sesion-piloto.txt.
```

## Resumen de la respuesta

- Planificó antes de actuar y detectó que no existía `.venv`, que el terminal tenía activado el de otra actividad y que solo había Python 3.13.
- Creó `.venv` e instaló las dependencias y Chromium. Versiones fijadas: pytest 9.2.0, pytest-cov 7.1.0, httpx 0.29.0, pytest-playwright 0.10.0 y pytest-html 4.2.0.
- Creó `pytest.ini`, `.coveragerc` y `tests/` con `unit/`, `integration/` y `e2e/`, y amplió `.gitignore`. No modificó la app.
- Verificación: `python -m pytest` da «no tests ran» (código 5), `--markers` muestra los tres marcadores, `--cov` lista los cuatro módulos y no se creó `taskflow.db`.
- Aviso: Starlette 1.10 marca como obsoleto usar `httpx` con `TestClient` y recomienda `httpx2`. Funciona, y se mantuvo `httpx`.

## Resultado

- **¿Funcionó a la primera?:** sí. El plan se aprobó sin cambios y la instalación y la configuración no dieron errores.
- **Iteraciones automáticas:** durante la planificación, un comando quedó esperando entrada y el agente lo detuvo y lo relanzó. Al verificar, `--cov` no mostraba las columnas de ramas por no haber datos, y lo comprobó importando los módulos.
- **Cambios que rechacé y motivo:** ninguno.
- **Commit:** pendiente. Mensaje propuesto: `test: preparar entorno de pruebas (prompt-01)`.
- **Decisión (propuesta, pendiente de confirmar):** aceptar el entorno y pasar a escribir las pruebas unitarias.
