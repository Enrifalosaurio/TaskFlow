# tests/unit/test_database.py
"""Pruebas unitarias de la dependencia que entrega la sesión de base de datos."""

from pathlib import Path

import pytest
from sqlalchemy.orm import Session

import database

pytestmark = pytest.mark.unit


def test_get_db_yields_session_and_closes_it(monkeypatch):
    """RF-08: get_db entrega una sesión, la cierra al final y no crea taskflow.db."""
    database_file = Path("taskflow.db")
    existed_before = database_file.exists()
    generator = database.get_db()

    session = next(generator)
    closed = []
    original_close = session.close

    def spy_close():
        closed.append(True)
        original_close()

    monkeypatch.setattr(session, "close", spy_close)

    assert isinstance(session, Session)
    assert session.get_bind() is database.engine
    assert closed == []

    with pytest.raises(StopIteration):
        next(generator)

    assert closed == [True]
    assert database_file.exists() == existed_before
