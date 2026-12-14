# tests/integration/test_persistence.py
"""Prueba de que las tareas sobreviven al cierre de la aplicación."""

from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

import main
from database import get_db
from models import Task

pytestmark = pytest.mark.integration


@pytest.fixture
def run_app(tmp_path, monkeypatch):
    """Arranca la aplicación sobre un fichero SQLite, como una ejecución completa.

    Cada uso crea su propio engine sobre el mismo fichero y lo descarta al salir.
    Entrega el cliente HTTP y el engine; las tablas las crea el lifespan.
    """
    database_url = f"sqlite:///{(tmp_path / 'persistencia.db').as_posix()}"

    @contextmanager
    def _run_app():
        engine = create_engine(database_url, connect_args={"check_same_thread": False})
        session_factory = sessionmaker(bind=engine, autoflush=False)

        def override_get_db():
            with session_factory() as session:
                yield session

        monkeypatch.setattr(main, "engine", engine)
        main.app.dependency_overrides[get_db] = override_get_db
        try:
            with TestClient(main.app) as client:
                yield client, engine
        finally:
            main.app.dependency_overrides.clear()
            engine.dispose()

    return _run_app


def test_task_survives_application_restart(run_app, tmp_path):
    """RF-08: una tarea creada sigue en el fichero tras cerrar y volver a abrir."""
    with run_app() as (client, first_engine):
        response = client.post(
            "/tasks/new",
            data={
                "title": "Persistente",
                "priority": "alta",
                "category": "Trabajo",
                "due_date": "2026-05-20",
            },
            follow_redirects=False,
        )
        assert response.status_code == 303

    assert (tmp_path / "persistencia.db").is_file()

    with run_app() as (client, second_engine):
        assert second_engine is not first_engine
        assert "Persistente" in client.get("/").text
        with Session(bind=second_engine) as session:
            task = session.scalars(select(Task)).one()
            assert task.title == "Persistente"
            assert task.priority.value == "alta"
            assert task.category.value == "Trabajo"
            assert task.due_date.isoformat() == "2026-05-20"
