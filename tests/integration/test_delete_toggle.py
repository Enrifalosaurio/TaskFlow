# tests/integration/test_delete_toggle.py
"""Pruebas de las rutas para eliminar, completar y reabrir tareas."""

from datetime import date

import pytest
from sqlalchemy import select

from models import Task
from tests.integration.helpers import (
    HUGE_ID,
    MISSING_ID,
    assert_not_found_page,
    snapshot,
)

pytestmark = pytest.mark.integration

COMPLETED_URL = "/?msg=Tarea%20completada"
REOPENED_URL = "/?msg=Tarea%20reabierta"


def task_states(db_session) -> dict[str, bool]:
    """Lee de nuevo la base de datos y devuelve el estado de cada tarea por título."""
    db_session.expire_all()
    return {task.title: task.completed for task in db_session.scalars(select(Task))}


# --- Eliminar ---------------------------------------------------------------


def test_delete_removes_only_that_task(client, db_session, make_task):
    """RF-04: eliminar borra la tarea indicada, conserva las demás y redirige."""
    task = make_task(title="Borrar")
    make_task(title="Conservar")

    response = client.post(f"/tasks/{task.id}/delete", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/?msg=Tarea%20eliminada"
    assert task_states(db_session) == {"Conservar": False}


def test_delete_with_get_is_not_allowed(client, db_session, make_task):
    """RF-04: una petición GET no puede borrar la tarea y devuelve 405."""
    task = make_task(title="Conservar")

    response = client.get(f"/tasks/{task.id}/delete", follow_redirects=False)

    assert response.status_code == 405
    assert task_states(db_session) == {"Conservar": False}


# --- Completar y reabrir ----------------------------------------------------


@pytest.mark.parametrize(
    ("completed", "location"),
    [(False, COMPLETED_URL), (True, REOPENED_URL)],
    ids=["completar", "reabrir"],
)
def test_toggle_changes_state_and_redirects(
    client, db_session, make_task, completed, location
):
    """RF-05: alternar cambia solo el estado de esa tarea y avisa del nuevo."""
    task = make_task(
        title="Alternar",
        description="No debe cambiar",
        due_date=date(2026, 3, 15),
        completed=completed,
    )
    make_task(title="Otra", completed=completed)
    target, other = snapshot(db_session)

    response = client.post(f"/tasks/{task.id}/toggle", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == location
    updated, untouched = snapshot(db_session)
    # La penúltima columna es «completed»: es la única que puede cambiar.
    assert updated == (*target[:-2], not completed, target[-1])
    assert untouched == other


@pytest.mark.parametrize(
    ("completed", "locations"),
    [
        (False, [COMPLETED_URL, REOPENED_URL]),
        (True, [REOPENED_URL, COMPLETED_URL]),
    ],
    ids=["desde_pendiente", "desde_completada"],
)
def test_toggle_twice_restores_original_state(
    client, db_session, make_task, completed, locations
):
    """RF-05: dos cambios seguidos dejan la tarea en su estado original."""
    task = make_task(title="Alternar", completed=completed)
    url = f"/tasks/{task.id}/toggle"

    responses = [client.post(url, follow_redirects=False) for _ in range(2)]

    assert [response.headers["location"] for response in responses] == locations
    assert task_states(db_session) == {"Alternar": completed}


# --- Id inexistente ---------------------------------------------------------


@pytest.mark.parametrize(
    "action",
    [
        pytest.param("delete", id="eliminar_RF04"),
        pytest.param("toggle", id="alternar_RF05"),
    ],
)
def test_missing_task_returns_404(client, db_session, make_task, action):
    """RF-04, RF-05: actuar sobre un id inexistente da 404 sin cambiar nada."""
    make_task(title="Conservar")

    response = client.post(f"/tasks/{MISSING_ID}/{action}", follow_redirects=False)

    assert_not_found_page(response)
    assert task_states(db_session) == {"Conservar": False}


# --- Defectos conocidos -----------------------------------------------------


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Defecto 3: un id de más de 64 bits provoca un error 500",
)
@pytest.mark.parametrize("action", ["delete", "toggle"])
def test_huge_id_returns_404(lenient_client, db_session, make_task, action):
    """RF-04, RF-05, RNF-02: un id enorme muestra la página de no encontrada."""
    make_task(title="Conservar")

    response = lenient_client.post(
        f"/tasks/{HUGE_ID}/{action}", follow_redirects=False
    )

    assert task_states(db_session) == {"Conservar": False}
    assert_not_found_page(response)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Defecto 4: un id no numérico devuelve el JSON 422 de FastAPI",
)
@pytest.mark.parametrize("action", ["delete", "toggle"])
def test_non_numeric_id_returns_404(client, action):
    """RF-04, RF-05, RNF-02: un id no numérico muestra la página de no encontrada."""
    response = client.post(f"/tasks/abc/{action}", follow_redirects=False)

    assert_not_found_page(response)
