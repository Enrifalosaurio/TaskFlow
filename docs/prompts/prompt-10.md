# Prompt 10. Revisión de validaciones y errores

**Requisitos:** RNF-02
**Objetivo de la iteración:** Pedir a la IA que audite los casos límite.
**Herramienta:** GitHub Copilot Chat, modo Ask (abrir un chat nuevo para este prompt)

## Prompt

```text
Contexto: estoy desarrollando "TaskFlow", una app web de gestión de tareas para estudiantes.
Stack obligatorio: Python 3.11+, FastAPI servido con Uvicorn, SQLAlchemy 2.x con SQLite,
validación con Pydantic, formularios con python-multipart, plantillas Jinja2 (Jinja2Templates)
y Bootstrap 5 por CDN. Se ejecuta con `uvicorn main:app --reload` desde la raíz del repo.
Norma: NO puedo escribir código manualmente; tú generas todo y yo copio ficheros COMPLETOS.
No generes tests (quedan fuera de esta fase).

Ficheros actuales: #file:main.py #file:schemas.py #file:templates/form.html #file:templates/base.html

Objetivo: revisa que la validación en servidor cumple RNF-02 sin escribir tests.
1. Enumera los casos límite que pueden romper la app: título vacío o solo espacios, título de más de
   200 caracteres, fecha inválida, prioridad o categoría manipuladas en el HTML, id inexistente,
   parámetros de filtro no válidos en la URL.
2. Indica cómo se comporta el código actual en cada caso.
3. Corrige los que no muestren un mensaje claro al usuario o produzcan un error 500.

Formato de salida: devuélveme cada fichero nuevo o modificado COMPLETO, en un bloque de código
por fichero, con su ruta relativa como comentario en la primera línea. No me des fragmentos ni
"el resto igual". Al final explica en 3 líneas cómo comprobar que funciona.
```

## Resultado (rellenar tras ejecutarlo)

- **¿Funcionó a la primera?:** Sí
- **Errores y prompts de corrección:** NA
- **Commit:** fix: RNF-02 revisión de validaciones (prompt-10)
