# tests/integration/helpers.py
"""Constantes y comprobaciones compartidas por las pruebas de integración."""

from sqlalchemy import select

from models import Task

HUGE_ID = "99999999999999999999"
MISSING_ID = 999


def snapshot(db_session) -> list[tuple]:
    """Lee de nuevo la base de datos y devuelve todas las tareas como tuplas."""
    db_session.expire_all()
    tasks = db_session.scalars(select(Task).order_by(Task.id)).all()
    return [
        (
            task.id,
            task.title,
            task.description,
            task.priority,
            task.category,
            task.due_date,
            task.completed,
            task.created_at,
        )
        for task in tasks
    ]


def assert_not_found_page(response):
    """Comprueba que la respuesta es la página de error de tarea no encontrada."""
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("text/html")
    assert "Tarea no encontrada" in response.text
    assert "La tarea solicitada no existe o ya fue eliminada." in response.text
