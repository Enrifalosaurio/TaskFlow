# tests/integration/test_smoke.py
"""Pruebas de humo: la aplicación arranca y sirve páginas y estáticos."""

import pytest

pytestmark = pytest.mark.integration


def test_list_with_empty_database_returns_200(client):
    """RNF-01: la aplicación arranca y muestra el listado sin tareas."""
    response = client.get("/")

    assert response.status_code == 200
    assert "Todavía no tienes tareas" in response.text


def test_stylesheet_is_served(client):
    """RNF-01: los ficheros estáticos se sirven correctamente."""
    response = client.get("/static/css/styles.css")

    assert response.status_code == 200
