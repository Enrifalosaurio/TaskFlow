# Prompt 07. Filtros, búsqueda y resaltado

**Requisitos:** RF-06, RF-07, RF-09, RF-10
**Objetivo de la iteración:** Mejoras del listado para ver de un vistazo qué vence pronto.
**Herramienta:** GitHub Copilot Chat, modo Ask (abrir un chat nuevo para este prompt)

## Prompt

```text
Contexto: estoy desarrollando "TaskFlow", una app web de gestión de tareas para estudiantes.
Stack obligatorio: Python 3.11+, FastAPI servido con Uvicorn, SQLAlchemy 2.x con SQLite,
validación con Pydantic, formularios con python-multipart, plantillas Jinja2 (Jinja2Templates)
y Bootstrap 5 por CDN. Se ejecuta con `uvicorn main:app --reload` desde la raíz del repo.
Norma: NO puedo escribir código manualmente; tú generas todo y yo copio ficheros COMPLETOS.
No generes tests (quedan fuera de esta fase).

Ficheros actuales: #file:main.py #file:models.py #file:templates/index.html #file:templates/base.html

Objetivo: amplía el listado GET /.
- RF-06: filtros por estado (todas/pendientes/completadas) y por prioridad, mediante parámetros
  de consulta (?status=&priority=).
- RF-10: filtro por categoría (?category=).
- RF-09: búsqueda por texto (?q=) en título y descripción, sin distinguir mayúsculas.
- Los filtros se combinan entre sí y se mantienen seleccionados en el formulario de filtros tras buscar.
  Añade un botón "Limpiar filtros".
- RF-07: resalta en el listado las tareas pendientes vencidas (fecha límite anterior a hoy) en rojo
  y las que vencen en las próximas 48 h en amarillo, con un badge "Vencida" / "Vence pronto".
  Calcula el estado de vencimiento en Python, no en la plantilla.
- Mantén el orden por fecha límite de RF-02.

Formato de salida: devuélveme cada fichero nuevo o modificado COMPLETO, en un bloque de código
por fichero, con su ruta relativa como comentario en la primera línea. No me des fragmentos ni
"el resto igual". Al final explica en 3 líneas cómo comprobar que funciona.
```

## Resultado (rellenar tras ejecutarlo)

- **¿Funcionó a la primera?:** Sí
- **Errores y prompts de corrección:** NA
- **Commit:** feat: RF-06 RF-07 RF-09 RF-10 filtros, búsqueda y resaltado de vencimientos (prompt-07)
