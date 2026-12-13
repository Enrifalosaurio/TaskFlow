# Prompt 09. Exportar a CSV

**Requisitos:** RF-12
**Objetivo de la iteración:** Descarga de las tareas.
**Herramienta:** GitHub Copilot Chat, modo Ask (abrir un chat nuevo para este prompt)

## Prompt

```text
Contexto: estoy desarrollando "TaskFlow", una app web de gestión de tareas para estudiantes.
Stack obligatorio: Python 3.11+, FastAPI servido con Uvicorn, SQLAlchemy 2.x con SQLite,
validación con Pydantic, formularios con python-multipart, plantillas Jinja2 (Jinja2Templates)
y Bootstrap 5 por CDN. Se ejecuta con `uvicorn main:app --reload` desde la raíz del repo.
Norma: NO puedo escribir código manualmente; tú generas todo y yo copio ficheros COMPLETOS.
No generes tests (quedan fuera de esta fase).

Ficheros actuales: #file:main.py #file:models.py #file:templates/index.html

Objetivo: implementa RF-12.
- GET /export.csv devuelve un CSV con todas las tareas (id, título, descripción, categoría,
  prioridad, fecha límite, completada, fecha de creación), separador ";" y codificación UTF-8
  con BOM para que Excel en español muestre bien las tildes.
- Debe descargarse como taskflow_tareas_AAAA-MM-DD.csv (cabecera Content-Disposition).
- Usa solo la librería estándar (csv, io); no añadas dependencias.
- Si hay filtros activos en el listado, el CSV debe exportar solo las tareas filtradas
  (reutiliza la misma lógica de filtrado, sin duplicarla).
- Añade un botón "Exportar CSV" en index.html que conserve los filtros actuales.

Formato de salida: devuélveme cada fichero nuevo o modificado COMPLETO, en un bloque de código
por fichero, con su ruta relativa como comentario en la primera línea. No me des fragmentos ni
"el resto igual". Al final explica en 3 líneas cómo comprobar que funciona.
```

## Resultado (rellenar tras ejecutarlo)

- **¿Funcionó a la primera?:** No
- **Errores y prompts de corrección:** Daba un internal server error, que se pasó al chat el trace como prompt. Lo solucionó cambiando una linea en index.html
- **Commit:** feat: RF-12 exportar tareas a CSV (prompt-09)
