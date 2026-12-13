# tests/integration/test_smoke.py
"""Pruebas de humo: la aplicación arranca y sirve páginas y estáticos."""

import pytest

pytestmark = pytest.mark.integration


def test_list_with_empty_database_returns_200(client):
    """RNF-01: la aplicación arranca y muestra el listado sin tareas."""
    response = client.get("/")

    assert response.status_code == 200


def test_created_task_appears_in_list(client, make_task):
    """RF-02: una tarea guardada aparece en el listado."""
    make_task(title="Entregar la práctica de pruebas")

    response = client.get("/")

    assert response.status_code == 200
    assert "Entregar la práctica de pruebas" in response.text


def test_stylesheet_is_served(client):
    """RNF-01: los ficheros estáticos se sirven correctamente."""
    response = client.get("/static/css/styles.css")

    assert response.status_code == 200
