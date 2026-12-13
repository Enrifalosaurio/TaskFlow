# Prompt 05. Crear tareas

**Requisitos:** RF-01, RNF-02
**Objetivo de la iteración:** Formulario de alta con validación y mensajes de error.
**Herramienta:** GitHub Copilot Chat, modo Ask (abrir un chat nuevo para este prompt)

## Prompt

```text
Contexto: estoy desarrollando "TaskFlow", una app web de gestión de tareas para estudiantes.
Stack obligatorio: Python 3.11+, FastAPI servido con Uvicorn, SQLAlchemy 2.x con SQLite,
validación con Pydantic, formularios con python-multipart, plantillas Jinja2 (Jinja2Templates)
y Bootstrap 5 por CDN. Se ejecuta con `uvicorn main:app --reload` desde la raíz del repo.
Norma: NO puedo escribir código manualmente; tú generas todo y yo copio ficheros COMPLETOS.
No generes tests (quedan fuera de esta fase).

Ficheros actuales: #file:main.py #file:models.py #file:schemas.py #file:templates/base.html #file:templates/index.html

Objetivo: implementa RF-01 (crear una tarea).
- GET /tasks/new muestra templates/form.html con: título (obligatorio), descripción (textarea),
  prioridad (select alta/media/baja), categoría (select Universidad/Trabajo/Personal) y fecha límite (input date).
- POST /tasks/new recibe los campos con Form(...) y los valida con TaskCreate de schemas.py.
- Si la validación falla, vuelve a mostrar el formulario con los valores introducidos y los mensajes
  de error junto a cada campo (clases is-invalid de Bootstrap), con código HTTP 422 (RNF-02).
- Si es correcta, guarda la tarea y redirige a / con RedirectResponse status 303 y ?msg=Tarea creada.
- form.html debe poder reutilizarse después para editar (título del formulario y acción configurables).

Formato de salida: devuélveme cada fichero nuevo o modificado COMPLETO, en un bloque de código
por fichero, con su ruta relativa como comentario en la primera línea. No me des fragmentos ni
"el resto igual". Al final explica en 3 líneas cómo comprobar que funciona.
```

## Resultado (rellenar tras ejecutarlo)

- **¿Funcionó a la primera?:** Sí
- **Errores y prompts de corrección:** NA
- **Commit:** feat: RF-01 formulario para crear tareas con validación (prompt-05)
