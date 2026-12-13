# tests/conftest.py
"""Fixtures comunes: base de datos aislada, cliente HTTP y datos de prueba."""

from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import main
from database import Base, get_db
from models import Category, Priority, Task


@pytest.fixture
def test_engine():
    """Motor SQLite en memoria, con las tablas creadas solo para este test.

    StaticPool hace que todas las conexiones compartan la misma base de datos y
    check_same_thread=False permite usarla desde el hilo de TestClient.
    """
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    """Sesión sobre la base de datos de prueba, que se cierra al terminar.

    La aplicación usa sus propias sesiones: tras modificar datos por HTTP hay que
    llamar a refresh() o expire_all() antes de comprobar objetos ya cargados.
    """
    with Session(bind=test_engine) as session:
        yield session


@pytest.fixture
def client(test_engine, monkeypatch):
    """Cliente HTTP de la aplicación conectado a la base de datos de prueba.

    Parchea main.engine para que el lifespan no cree taskflow.db y sustituye
    get_db para que cada petición abra su propia sesión, como en producción.
    """
    session_factory = sessionmaker(bind=test_engine, autoflush=False)

    def override_get_db():
        with session_factory() as session:
            yield session

    monkeypatch.setattr(main, "engine", test_engine)
    main.app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(main.app) as test_client:
            yield test_client
    finally:
        main.app.dependency_overrides.clear()


@pytest.fixture
def make_task(db_session):
    """Factoría que crea y guarda una tarea válida.

    Cualquier campo de Task se puede sobrescribir pasando su nombre como
    argumento; devuelve la tarea ya guardada.
    """

    def _make_task(**overrides):
        fields = {
            "title": "Tarea de prueba",
            "description": None,
            "priority": Priority.MEDIA,
            "category": Category.PERSONAL,
            "due_date": None,
            "completed": False,
        }
        fields.update(overrides)
        task = Task(**fields)
        db_session.add(task)
        db_session.commit()
        db_session.refresh(task)
        return task

    return _make_task


@pytest.fixture
def fixed_today(monkeypatch):
    """Fija el valor de date.today() que ve main.

    Devuelve una función que recibe la fecha deseada (por defecto 2026-01-15),
    sustituye main.date por una subclase de date y retorna esa fecha.
    """

    def _fix_today(day: date = date(2026, 1, 15)) -> date:
        class FakeDate(date):
            @classmethod
            def today(cls):
                return day

        monkeypatch.setattr(main, "date", FakeDate)
        return day

    return _fix_today
