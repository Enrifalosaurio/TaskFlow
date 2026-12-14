# tests/e2e/conftest.py
"""Fixtures de las pruebas de interfaz: servidor real y base de datos en fichero."""

import socket
import threading
import time
import urllib.request

import pytest
import uvicorn
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import main
from database import Base, get_db

STARTUP_TIMEOUT = 10


@pytest.fixture(scope="session")
def e2e_engine(tmp_path_factory):
    """Motor SQLite sobre un fichero temporal, compartido con el servidor."""
    db_file = tmp_path_factory.mktemp("e2e") / "e2e.db"
    engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()


def _patch_app(monkeypatch, engine):
    """Conecta la aplicación a la base de datos de las pruebas de interfaz."""
    session_factory = sessionmaker(bind=engine, autoflush=False)

    def override_get_db():
        with session_factory() as session:
            yield session

    monkeypatch.setattr(main, "engine", engine)
    monkeypatch.setitem(main.app.dependency_overrides, get_db, override_get_db)


def _wait_until_ready(server, thread, url):
    """Espera a que el servidor arranque y responda a una petición HTTP."""
    deadline = time.monotonic() + STARTUP_TIMEOUT
    while not server.started:
        if not thread.is_alive() or time.monotonic() > deadline:
            raise RuntimeError("El servidor de pruebas no ha arrancado.")
        # Espera corta que termina antes si el hilo del servidor muere.
        thread.join(timeout=0.05)

    # Sin proxy: la petición es a 127.0.0.1.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(f"{url}/tasks/new", timeout=STARTUP_TIMEOUT) as response:
        response.read()


@pytest.fixture(scope="session")
def base_url(e2e_engine):
    """Arranca uvicorn en un hilo, en un puerto libre, y devuelve su URL.

    Sustituye a la fixture base_url de pytest-playwright, de modo que
    page.goto("/") apunta a este servidor. Es de sesión porque
    browser_context_args, también de sesión, depende de ella.
    """
    with pytest.MonkeyPatch.context() as monkeypatch:
        _patch_app(monkeypatch, e2e_engine)

        # El socket ya queda enlazado: nadie puede ocupar el puerto entretanto.
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            url = f"http://127.0.0.1:{sock.getsockname()[1]}"

            server = uvicorn.Server(uvicorn.Config(main.app, log_level="warning"))
            thread = threading.Thread(
                target=server.run, kwargs={"sockets": [sock]}, daemon=True
            )
            thread.start()
            try:
                _wait_until_ready(server, thread, url)
                yield url
            finally:
                server.should_exit = True
                thread.join(timeout=STARTUP_TIMEOUT)


@pytest.fixture
def test_engine(e2e_engine):
    """Vacía la base de datos del servidor antes de cada test.

    Sustituye a la fixture test_engine de tests/conftest.py, así que
    db_session y make_task escriben en la base de datos que usa el servidor.
    """
    Base.metadata.drop_all(bind=e2e_engine)
    Base.metadata.create_all(bind=e2e_engine)
    return e2e_engine


@pytest.fixture(autouse=True)
def isolated_app(test_engine, monkeypatch):
    """Vuelve a instalar en cada test la base de datos de las pruebas.

    La fixture client de otros tests vacía dependency_overrides; sin esto, si
    los tests se intercalaran, el servidor usaría taskflow.db.
    """
    _patch_app(monkeypatch, test_engine)
