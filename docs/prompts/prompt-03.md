# Prompt 03. Esquemas Pydantic

**Requisitos:** RNF-02
**Objetivo de la iteración:** Validación en servidor centralizada en schemas.py.
**Herramienta:** GitHub Copilot Chat, modo Ask (abrir un chat nuevo para este prompt)

## Prompt

```text
Contexto: estoy desarrollando "TaskFlow", una app web de gestión de tareas para estudiantes.
Stack obligatorio: Python 3.11+, FastAPI servido con Uvicorn, SQLAlchemy 2.x con SQLite,
validación con Pydantic, formularios con python-multipart, plantillas Jinja2 (Jinja2Templates)
y Bootstrap 5 por CDN. Se ejecuta con `uvicorn main:app --reload` desde la raíz del repo.
Norma: NO puedo escribir código manualmente; tú generas todo y yo copio ficheros COMPLETOS.
No generes tests (quedan fuera de esta fase).

Ficheros actuales: #file:models.py #file:database.py #file:docs/requisitos.md

Objetivo: crea schemas.py con los modelos Pydantic v2 para validar los datos de los formularios (RNF-02).
- TaskCreate y TaskUpdate: title obligatorio (sin espacios al principio/final, no vacío, máx. 200),
  description opcional, priority y category usando los Enum de models.py, due_date opcional.
- Si el formulario envía la fecha vacía ("") debe convertirse en None, no dar error.
- Una fecha con formato inválido debe producir un error con mensaje claro en español.
- Los mensajes de error deben estar en español y ser comprensibles para el usuario final.
- TaskOut con from_attributes=True para leer desde el modelo ORM.

Formato de salida: devuélveme cada fichero nuevo o modificado COMPLETO, en un bloque de código
por fichero, con su ruta relativa como comentario en la primera línea. No me des fragmentos ni
"el resto igual". Al final explica en 3 líneas cómo comprobar que funciona.
```

## Resultado (rellenar tras ejecutarlo)

- **¿Funcionó a la primera?:** No, surgió un error de imports de python.
- **Errores y prompts de corrección:** Se pegó el error en el chat y lo solucionó cambiando el import.
- **Commit:** feat: RNF-02 esquemas Pydantic de validación (prompt-03)
