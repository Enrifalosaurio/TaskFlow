# tests/integration/conftest.py
"""Fixtures propias de las pruebas de integración."""

import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def lenient_client(client):
    """Cliente que devuelve un 500 en lugar de relanzar la excepción del servidor.

    Depende de client para reutilizar la base de datos de prueba y el parche de
    main.engine; no necesita ejecutar de nuevo el lifespan.
    """
    return TestClient(main.app, raise_server_exceptions=False)
