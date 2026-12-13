# tests/unit/test_filters.py
"""Pruebas unitarias de la validación de los filtros de URL."""

import pytest

from main import filter_validation_message

pytestmark = pytest.mark.unit

# Los valores y mensajes se escriben a mano, sin derivarlos de los enums, para
# que las pruebas detecten si las distintas listas se desincronizan.
STATUS_INVALID = "El estado no es válido. Usa all, pending o completed."
PRIORITY_INVALID = "La prioridad no es válida. Usa alta, media o baja."
CATEGORY_INVALID = "La categoría no es válida. Usa Universidad, Trabajo o Personal."


@pytest.mark.parametrize(
    "status",
    ["", "all", "pending", "completed"],
    ids=["vacio", "all", "pending", "completed"],
)
def test_valid_status_has_no_message(status):
    """RF-06: cada estado permitido, o vacío, no produce mensaje."""
    assert filter_validation_message(status, "", "") is None


@pytest.mark.parametrize(
    "priority",
    ["", "alta", "media", "baja"],
    ids=["vacia", "alta", "media", "baja"],
)
def test_valid_priority_has_no_message(priority):
    """RF-06: cada prioridad permitida, o vacía, no produce mensaje."""
    assert filter_validation_message("all", priority, "") is None


@pytest.mark.parametrize(
    "category",
    ["", "Universidad", "Trabajo", "Personal"],
    ids=["vacia", "universidad", "trabajo", "personal"],
)
def test_valid_category_has_no_message(category):
    """RF-10: cada categoría permitida, o vacía, no produce mensaje."""
    assert filter_validation_message("all", "", category) is None


@pytest.mark.parametrize(
    ("status", "priority", "category", "message"),
    [
        ("ALL", "", "", STATUS_INVALID),
        ("all", "Alta", "", PRIORITY_INVALID),
        ("all", "", "personal", CATEGORY_INVALID),
    ],
    ids=["status_ALL", "priority_Alta", "category_personal"],
)
def test_invalid_filter_returns_its_message(status, priority, category, message):
    """RF-06, RNF-02: un valor con otras mayúsculas se rechaza con su mensaje."""
    assert filter_validation_message(status, priority, category) == message


def test_all_invalid_filters_return_one_ordered_message():
    """RF-06, RNF-02: tres filtros inválidos dan un único mensaje, en orden."""
    message = filter_validation_message("ALL", "Alta", "personal")

    assert message == f"{STATUS_INVALID} {PRIORITY_INVALID} {CATEGORY_INVALID}"
