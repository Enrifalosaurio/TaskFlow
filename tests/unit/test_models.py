# tests/unit/test_models.py
"""Pruebas unitarias de los enums de prioridad y categoría."""

import pytest

from models import Category, Priority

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
