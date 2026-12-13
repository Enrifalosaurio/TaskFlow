# Prompt 06. Editar, eliminar y completar

**Requisitos:** RF-03, RF-04, RF-05
**Objetivo de la iteración:** Resto del CRUD sobre el listado.
**Herramienta:** GitHub Copilot Chat, modo Ask (abrir un chat nuevo para este prompt)

## Prompt

```text
Contexto: estoy desarrollando "TaskFlow", una app web de gestión de tareas para estudiantes.
Stack obligatorio: Python 3.11+, FastAPI servido con Uvicorn, SQLAlchemy 2.x con SQLite,
validación con Pydantic, formularios con python-multipart, plantillas Jinja2 (Jinja2Templates)
y Bootstrap 5 por CDN. Se ejecuta con `uvicorn main:app --reload` desde la raíz del repo.
Norma: NO puedo escribir código manualmente; tú generas todo y yo copio ficheros COMPLETOS.
No generes tests (quedan fuera de esta fase).

Ficheros actuales: #file:main.py #file:schemas.py #file:models.py #file:templates/index.html #file:templates/form.html #file:templates/base.html

Objetivo: implementa RF-03, RF-04 y RF-05.
- RF-03: GET /tasks/{id}/edit muestra form.html con los datos de la tarea; POST /tasks/{id}/edit
  valida con TaskUpdate y guarda. Mismo tratamiento de errores que al crear.
- RF-04: POST /tasks/{id}/delete elimina la tarea. En index.html el botón Eliminar debe pedir
  confirmación con un modal de Bootstrap (no uses alert/confirm de JavaScript).
- RF-05: POST /tasks/{id}/toggle cambia completada/pendiente. Las completadas se muestran tachadas
  o atenuadas en el listado.
- Si el id no existe, devuelve 404 con una página de error sencilla que herede de base.html.
- Tras cada acción, redirige a / (303) con un ?msg= adecuado.
- Añade en index.html una columna de acciones con botones Editar, Completar/Reabrir y Eliminar.

Formato de salida: devuélveme cada fichero nuevo o modificado COMPLETO, en un bloque de código
por fichero, con su ruta relativa como comentario en la primera línea. No me des fragmentos ni
"el resto igual". Al final explica en 3 líneas cómo comprobar que funciona.
```

## Resultado (rellenar tras ejecutarlo)

- **¿Funcionó a la primera?:** Sí
- **Errores y prompts de corrección:** NA
- **Commit:** feat: RF-03 RF-04 RF-05 editar, eliminar y completar tareas (prompt-06)
