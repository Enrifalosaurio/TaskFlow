# Prompt 01. requirements.txt y entorno

**Requisitos:** RNF-01
**Objetivo de la iteración:** Fijar dependencias y comandos de arranque antes de escribir la app.
**Herramienta:** GitHub Copilot Chat, modo Ask (abrir un chat nuevo para este prompt)

## Prompt

```text
Contexto: estoy desarrollando "TaskFlow", una app web de gestión de tareas para estudiantes.
Stack obligatorio: Python 3.11+, FastAPI servido con Uvicorn, SQLAlchemy 2.x con SQLite,
validación con Pydantic, formularios con python-multipart, plantillas Jinja2 (Jinja2Templates)
y Bootstrap 5 por CDN. Se ejecuta con `uvicorn main:app --reload` desde la raíz del repo.
Norma: NO puedo escribir código manualmente; tú generas todo y yo copio ficheros COMPLETOS.
No generes tests (quedan fuera de esta fase).

Arquitectura: #file:docs/arquitectura.md

Objetivo: prepara el entorno (RNF-01).
- Genera requirements.txt con TODAS las dependencias necesarias para el stack, con versiones
  fijadas (==) compatibles entre sí y recientes.
- Dame los comandos exactos para Windows (PowerShell) para activar el entorno virtual .venv
  que ya existe en la raíz del repo, instalar las dependencias y comprobar que se instalaron.
- Dame un .gitignore completo para este proyecto Python (incluye .venv, __pycache__ y el
  fichero de base de datos SQLite).

Formato de salida: devuélveme cada fichero nuevo o modificado COMPLETO, en un bloque de código
por fichero, con su ruta relativa como comentario en la primera línea. No me des fragmentos ni
"el resto igual". Al final explica en 3 líneas cómo comprobar que funciona.
```

## Resultado (rellenar tras ejecutarlo)

- **¿Funcionó a la primera?:** Si
- **Errores y prompts de corrección:** NA
- **Commit:** build: RNF-01 requirements.txt y .gitignore (prompt-01)
