# Prompt 02. Base de datos y modelo

**Requisitos:** RF-08, RF-10, RNF-04
**Objetivo de la iteración:** Capa de persistencia separada del resto (database.py y models.py).
**Herramienta:** GitHub Copilot Chat, modo Ask (abrir un chat nuevo para este prompt)

## Prompt

```text
Contexto: estoy desarrollando "TaskFlow", una app web de gestión de tareas para estudiantes.
Stack obligatorio: Python 3.11+, FastAPI servido con Uvicorn, SQLAlchemy 2.x con SQLite,
validación con Pydantic, formularios con python-multipart, plantillas Jinja2 (Jinja2Templates)
y Bootstrap 5 por CDN. Se ejecuta con `uvicorn main:app --reload` desde la raíz del repo.
Norma: NO puedo escribir código manualmente; tú generas todo y yo copio ficheros COMPLETOS.
No generes tests (quedan fuera de esta fase).

Documentación: #file:docs/requisitos.md #file:docs/arquitectura.md #file:requirements.txt

Objetivo: crea la capa de persistencia (RF-08), separada de las rutas (RNF-04).
- database.py: engine de SQLite en el fichero taskflow.db (con check_same_thread=False),
  SessionLocal, clase Base declarativa (estilo SQLAlchemy 2.x) y la dependencia get_db()
  para FastAPI que abre y cierra la sesión.
- models.py: modelo Task con id, title (obligatorio, máx. 200), description (opcional),
  priority (alta/media/baja, por defecto media), category (Universidad/Trabajo/Personal,
  por defecto Personal), due_date (date, opcional), completed (bool, por defecto False) y
  created_at (datetime, automático). Usa Mapped y mapped_column. Define las opciones de
  prioridad y categoría como Enum de Python reutilizable.
- Comenta brevemente cada clase y función.

Formato de salida: devuélveme cada fichero nuevo o modificado COMPLETO, en un bloque de código
por fichero, con su ruta relativa como comentario en la primera línea. No me des fragmentos ni
"el resto igual". Al final explica en 3 líneas cómo comprobar que funciona.
```

## Resultado (rellenar tras ejecutarlo)

- **¿Funcionó a la primera?:** Si
- **Errores y prompts de corrección:** Se añadió un prompt adicional para crear una entrada de test en la BD.
```text
Genera el comando python por terminal para añadir una instancia a la base de datos de prueba.
```
- **Commit:** feat: RF-08 RF-10 modelo Task y conexión SQLite (prompt-02)