# Prompt 11. README e instrucciones

**Requisitos:** RNF-01
**Objetivo de la iteración:** Documentación de instalación y uso para la entrega.
**Herramienta:** GitHub Copilot Chat, modo Ask (abrir un chat nuevo para este prompt)

## Prompt

```text
Contexto: estoy desarrollando "TaskFlow", una app web de gestión de tareas para estudiantes.
Stack obligatorio: Python 3.11+, FastAPI servido con Uvicorn, SQLAlchemy 2.x con SQLite,
validación con Pydantic, formularios con python-multipart, plantillas Jinja2 (Jinja2Templates)
y Bootstrap 5 por CDN. Se ejecuta con `uvicorn main:app --reload` desde la raíz del repo.
Norma: NO puedo escribir código manualmente; tú generas todo y yo copio ficheros COMPLETOS.
No generes tests (quedan fuera de esta fase).

Documentación y código: #file:docs/idea.md #file:docs/requisitos.md #file:requirements.txt #file:main.py

Objetivo: genera README.md para el repositorio público.
- Descripción breve de TaskFlow y lista de funcionalidades con sus IDs de requisito.
- Stack tecnológico.
- Requisitos previos (versión de Python).
- Instalación y ejecución en local paso a paso para Windows y para Linux/macOS
  (clonar, crear y activar .venv, pip install -r requirements.txt, uvicorn main:app --reload).
- URLs útiles: la app y la documentación automática /docs.
- Estructura del proyecto (árbol de ficheros con una línea por fichero).
- Sección indicando que todo el código se ha generado con GitHub Copilot Chat (modo Ask) y que
  las conversaciones están en docs/prompts/.

Formato de salida: el README.md COMPLETO en un único bloque de código markdown.
Repo de GitHub: https://github.com/Enrifalosaurio/TaskFlow.git
```

## Resultado (rellenar tras ejecutarlo)

- **¿Funcionó a la primera?:** Si
- **Errores y prompts de corrección:** Se tuvo que borrar unas comillas que daban error en el markdown al copiar y pegar.
- **Commit:** docs: RNF-01 README con instalación y uso (prompt-11)
