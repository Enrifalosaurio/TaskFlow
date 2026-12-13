# Prompt 04. Esqueleto de la app y listado

**Requisitos:** RF-02, RF-08, RNF-01, RNF-03
**Objetivo de la iteración:** Primera versión que arranca y muestra el listado.
**Herramienta:** GitHub Copilot Chat, modo Ask (abrir un chat nuevo para este prompt)

## Prompt

```text
Contexto: estoy desarrollando "TaskFlow", una app web de gestión de tareas para estudiantes.
Stack obligatorio: Python 3.11+, FastAPI servido con Uvicorn, SQLAlchemy 2.x con SQLite,
validación con Pydantic, formularios con python-multipart, plantillas Jinja2 (Jinja2Templates)
y Bootstrap 5 por CDN. Se ejecuta con `uvicorn main:app --reload` desde la raíz del repo.
Norma: NO puedo escribir código manualmente; tú generas todo y yo copio ficheros COMPLETOS.
No generes tests (quedan fuera de esta fase).

Ficheros actuales: #file:database.py #file:models.py #file:schemas.py #file:requirements.txt

Objetivo: crea el esqueleto de la aplicación y el listado de tareas.
- main.py: instancia FastAPI con título "TaskFlow", crea las tablas al arrancar
  (Base.metadata.create_all), monta /static, configura Jinja2Templates en la carpeta templates
  y define GET / que lista las tareas ordenadas por due_date ascendente, con las tareas
  sin fecha al final (RF-02).
- templates/base.html: layout con Bootstrap 5 por CDN, navbar con enlaces (Tareas, Nueva tarea),
  zona para mostrar un mensaje informativo recibido por el parámetro ?msg= de la URL y bloque content.
  Debe ser responsive (RNF-03).
- templates/index.html: hereda de base.html; tabla con título, categoría, prioridad (badge de color),
  fecha límite y estado. Si no hay tareas, mensaje de lista vacía.
- static/css/styles.css con los estilos mínimos propios.
- Organiza el código para que las rutas no contengan la lógica de base de datos de forma
  repetida (RNF-04) y comenta cada ruta.

Formato de salida: devuélveme cada fichero nuevo o modificado COMPLETO, en un bloque de código
por fichero, con su ruta relativa como comentario en la primera línea. No me des fragmentos ni
"el resto igual". Al final explica en 3 líneas cómo comprobar que funciona.
```

## Resultado (rellenar tras ejecutarlo)

- **¿Funcionó a la primera?:** Sí
- **Errores y prompts de corrección:** NA
- **Commit:** feat: RF-02 esqueleto FastAPI y listado de tareas (prompt-04)
