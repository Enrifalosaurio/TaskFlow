# database.py
"""Configuración de la base de datos SQLite y las sesiones de la aplicación."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DATABASE_URL = "sqlite:///./taskflow.db"

# El motor guarda la base de datos en la raíz desde la que se inicia Uvicorn.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

# Fábrica de sesiones independientes para las operaciones de base de datos.
SessionLocal: sessionmaker[Session] = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    """Base declarativa común para los modelos SQLAlchemy."""


def get_db() -> Generator[Session, None, None]:
    """Proporciona una sesión y la cierra al terminar la petición."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()