Se debe seguir la siguiente arquitectura:
- Python 3.11+ con **FastAPI**, servido con **Uvicorn**
- **SQLite** vía **SQLAlchemy 2.x** (o SQLModel) como base de datos local
- Formularios HTML con `python-multipart`; validación con **Pydantic**
- Documentación automática de la API en `/docs` (Swagger)
- Plantillas **Jinja2** (`Jinja2Templates` de FastAPI) + **Bootstrap 5** por CDN (sin build de frontend)
- `requirements.txt` con dependencias fijadas