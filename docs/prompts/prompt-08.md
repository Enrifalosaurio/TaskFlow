# Prompt 08. Panel de estadísticas

**Requisitos:** RF-11
**Objetivo de la iteración:** Visualizar el progreso con Chart.js.
**Herramienta:** GitHub Copilot Chat, modo Ask (abrir un chat nuevo para este prompt)

## Prompt

```text
Contexto: estoy desarrollando "TaskFlow", una app web de gestión de tareas para estudiantes.
Stack obligatorio: Python 3.11+, FastAPI servido con Uvicorn, SQLAlchemy 2.x con SQLite,
validación con Pydantic, formularios con python-multipart, plantillas Jinja2 (Jinja2Templates)
y Bootstrap 5 por CDN. Se ejecuta con `uvicorn main:app --reload` desde la raíz del repo.
Norma: NO puedo escribir código manualmente; tú generas todo y yo copio ficheros COMPLETOS.
No generes tests (quedan fuera de esta fase).

Ficheros actuales: #file:main.py #file:models.py #file:templates/base.html

Objetivo: implementa RF-11.
- GET /stats calcula en el servidor: total de tareas, completadas, pendientes, vencidas,
  % completadas, número de tareas por prioridad y por categoría.
- templates/stats.html (hereda de base.html) muestra tarjetas con los totales y dos gráficos con
  Chart.js por CDN: un doughnut de completadas/pendientes y un gráfico de barras por prioridad.
- Pasa los datos a JavaScript de forma segura (filtro tojson de Jinja2).
- Si no hay tareas, muestra un mensaje en lugar de gráficos vacíos.
- Añade el enlace "Estadísticas" a la navbar de base.html.

Formato de salida: devuélveme cada fichero nuevo o modificado COMPLETO, en un bloque de código
por fichero, con su ruta relativa como comentario en la primera línea. No me des fragmentos ni
"el resto igual". Al final explica en 3 líneas cómo comprobar que funciona.
```

## Resultado (rellenar tras ejecutarlo)

- **¿Funcionó a la primera?:** Sí
- **Errores y prompts de corrección:** NA
- **Commit:** feat: RF-11 estadísticas con Chart.js (prompt-08)
