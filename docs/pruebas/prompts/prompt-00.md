# Prompt 00. Sesión piloto: `/init` y plan de pruebas

**Fecha:** 13/12/2026

**Herramienta y modelo:** Claude Code (extensión de VS Code).
`/init` con `claude-sonnet-5-5`; plan de pruebas con `claude-opus-5-5`.

**Transcripción:** [`../transcripciones/sesion-piloto.txt`](../transcripciones/sesion-piloto.txt)

## Prompt exacto

### 1. Inicialización

```text
/init
```

### 2. Corrección al rechazar el plan de CLAUDE.md

```text
Añade tambíen las siguientes reglas al claude.md:
no tocar el código de la app salvo que se pida explícitamente un fix, tests en tests/ con marcadores unit/integration/e2e, docstring con el requisito en cada test, comandos para Windows/PowerShell, commits con el formato test: ... (prompt-NN).
```

### 3. Plan de pruebas

```text
Contexto: TaskFlow es una app FastAPI + SQLAlchemy 2 + SQLite + Jinja2 que
desarrollé en una actividad anterior. Ahora tengo que crear su batería de
pruebas automatizadas con pytest. Todo el código y la documentación los
generas tú; yo no escribo nada a mano. Sigue las reglas de CLAUDE.md.

Ficheros: @main.py @schemas.py @models.py @database.py @templates/index.html
@docs/requisitos.md

Objetivo: analiza la aplicación y redacta docs/pruebas/plan-pruebas.md, en
español, con estas secciones:
1. Mapa de la aplicación: qué pieza de código implementa cada requisito
   (RF-01..RF-12, RNF-01..RNF-04), con rutas HTTP y funciones.
2. Funcionalidades críticas y riesgos: qué puede fallar en cada una.
3. Matriz de priorización: tabla con requisito, impacto, probabilidad de
   fallo, prioridad (crítica/alta/media/baja) y nivel de prueba (unitaria,
   integración, interfaz). Justifica la prioridad en una línea.
4. Alcance: qué se prueba y qué queda fuera, con el motivo.
5. Estrategia técnica: herramientas (pytest, TestClient, pytest-cov,
   Playwright, pytest-html), cómo aislar la base de datos sin modificar la
   app, cómo tratar las fechas que dependen de date.today(), y cualquier
   dificultad del código que afecte a las pruebas.
6. Casos límite y posibles defectos que convenga buscar.
7. Objetivos medibles: número aproximado de tests por nivel y cobertura
   objetivo.

Restricciones: no crees ni modifiques ningún fichero de código y no
escribas tests todavía; solo el documento. Basa cada afirmación en el código
real y cita el fichero y la función.

Primero muéstrame el plan del documento; cuando lo apruebe, créalo.
```

## Resumen de la respuesta

- **`/init`:** leyó el repositorio y propuso un `CLAUDE.md` con el proyecto, los comandos, la arquitectura y las convenciones. Tras la corrección añadió la sección «Rules» con las cinco reglas. Avisó de que faltaban `tests/`, pytest y httpx, y de que el `README.md` atribuye todo el código a GitHub Copilot.
- **Plan de pruebas:** presentó el plan del documento y, una vez aprobado, creó [`../plan-pruebas.md`](../plan-pruebas.md) con las siete secciones. Comprobó en SQLite que la búsqueda no ignora mayúsculas con tildes y que `%` no se escapa. No tocó código ni hizo commit.

## Resultado

- **¿Funcionó a la primera?:** `/init`, no: hubo que rechazar el primer plan para añadir las reglas. Plan de pruebas, sí: se aprobó sin cambios.
- **Iteraciones automáticas:** en `/init`, el agente revisó su plan con tres ediciones tras el rechazo e intentó cerrar un modo plan en el que ya no estaba (error de herramienta, se recuperó solo). Un comando de exploración terminó con código 2 sin afectar al resultado. En el plan de pruebas no hubo correcciones.
- **Cambios que rechacé y motivo:** el primer plan de `CLAUDE.md`, porque no incluía las reglas de trabajo (no tocar la app, marcadores, docstrings, PowerShell y formato de commit).
- **Commit:** `d132067` «Set-Up para generar los tests con code.» (`CLAUDE.md`, `plan-pruebas.md` y la transcripción). No sigue el formato `test: ... (prompt-NN)`.
- **Decisión (propuesta, pendiente de confirmar):** aceptar `CLAUDE.md` y el plan de pruebas como base de las siguientes iteraciones.
