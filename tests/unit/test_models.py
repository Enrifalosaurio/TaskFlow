# tests/unit/test_models.py
"""Pruebas unitarias de los enums y de los valores por defecto de Task."""

from datetime import datetime

import pytest

from models import Category, Priority, Task

pytestmark = pytest.mark.unit


def test_priority_values():
    """RF-06: las prioridades disponibles son alta, media y baja."""
    assert [item.value for item in Priority] == ["alta", "media", "baja"]


def test_category_values():
    """RF-10: las categorías disponibles son Universidad, Trabajo y Personal."""
    assert [item.value for item in Category] == [
        "Universidad",
        "Trabajo",
        "Personal",
    ]


def test_saved_task_gets_default_values(db_session):
    """RF-08, RF-10: al guardar solo el título se rellenan los demás valores."""
    before = datetime.now()
    task = Task(title="Solo título")
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)
    after = datetime.now()

    assert task.priority is Priority.MEDIA
    assert task.category is Category.PERSONAL
    assert task.completed is False
    assert before <= task.created_at <= after
