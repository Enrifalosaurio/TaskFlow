# tests/integration/test_queries.py
"""Pruebas de la consulta de tareas: orden, filtros y búsqueda."""

from datetime import date

import pytest

from main import get_filtered_tasks
from models import Category, Priority

pytestmark = pytest.mark.integration


@pytest.fixture
def search(db_session):
    """Ejecuta get_filtered_tasks y devuelve los títulos en el orden obtenido."""

    def _search(status="all", priority="", category="", q=""):
        tasks = get_filtered_tasks(db_session, status, priority, category, q)
        return [task.title for task in tasks]

    return _search


# --- Orden ------------------------------------------------------------------


def test_tasks_are_sorted_by_due_date_with_undated_last(make_task, search):
    """RF-02: se ordena por fecha límite y las tareas sin fecha van al final."""
    make_task(title="Sin fecha", due_date=None)
    make_task(title="Marzo", due_date=date(2026, 3, 1))
    make_task(title="Enero", due_date=date(2026, 1, 1))
    make_task(title="Febrero", due_date=date(2026, 2, 1))

    assert search() == ["Enero", "Febrero", "Marzo", "Sin fecha"]


@pytest.mark.parametrize(
    "due_date",
    [date(2026, 3, 1), None],
    ids=["misma_fecha", "sin_fecha"],
)
def test_ties_are_sorted_by_id(make_task, search, due_date):
    """RF-02: con la misma fecha, o sin fecha, desempata el id menor."""
    # Los id se insertan en orden inverso para no depender del orden de alta.
    make_task(id=20, title="Id 20", due_date=due_date)
    make_task(id=10, title="Id 10", due_date=due_date)

    assert search() == ["Id 10", "Id 20"]


# --- Filtros ----------------------------------------------------------------


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        ("all", ["Pendiente", "Completada"]),
        ("", ["Pendiente", "Completada"]),
        ("pending", ["Pendiente"]),
        ("completed", ["Completada"]),
    ],
    ids=["all", "vacio", "pending", "completed"],
)
def test_filter_by_status(make_task, search, status, expected):
    """RF-06: el filtro de estado selecciona las tareas y vacío equivale a all."""
    make_task(title="Pendiente", completed=False)
    make_task(title="Completada", completed=True)

    assert search(status=status) == expected


@pytest.mark.parametrize("priority", list(Priority), ids=lambda item: item.value)
def test_filter_by_priority(make_task, search, priority):
    """RF-06: el filtro de prioridad devuelve solo las tareas de esa prioridad."""
    for item in Priority:
        make_task(title=item.value, priority=item)

    assert search(priority=priority.value) == [priority.value]


@pytest.mark.parametrize("category", list(Category), ids=lambda item: item.value)
def test_filter_by_category(make_task, search, category):
    """RF-06, RF-10: el filtro de categoría devuelve solo las de esa categoría."""
    for item in Category:
        make_task(title=item.value, category=item)

    assert search(category=category.value) == [category.value]


def test_filters_are_combined(make_task, search):
    """RF-06, RF-09: estado, prioridad, categoría y texto se aplican a la vez."""
    matching = {
        "completed": False,
        "priority": Priority.ALTA,
        "category": Category.TRABAJO,
    }
    make_task(title="Informe buscado", **matching)
    make_task(title="Informe completado", **{**matching, "completed": True})
    make_task(title="Informe de prioridad baja", **{**matching, "priority": Priority.BAJA})
    make_task(title="Informe personal", **{**matching, "category": Category.PERSONAL})
    make_task(title="Sin la palabra", **matching)

    result = search(
        status="pending", priority="alta", category="Trabajo", q="informe"
    )

    assert result == ["Informe buscado"]


# --- Búsqueda ---------------------------------------------------------------


@pytest.mark.parametrize(
    "query",
    ["informe", "INFORME", "InFoRmE"],
    ids=["minusculas", "mayusculas", "mezcla"],
)
def test_search_matches_title_and_description_ignoring_case(
    make_task, search, query
):
    """RF-09: busca en título y descripción sin distinguir mayúsculas ASCII."""
    make_task(title="Informe final")
    make_task(title="Reunión", description="Preparar el INFORME mensual")
    make_task(title="Compra", description="Leche y pan")

    assert search(q=query) == ["Informe final", "Reunión"]


def test_search_with_only_spaces_does_not_filter(make_task, search):
    """RF-09: un texto de búsqueda con solo espacios no filtra."""
    make_task(title="Primera")
    make_task(title="Segunda")

    assert search(q="   ") == ["Primera", "Segunda"]


# --- Defectos conocidos -----------------------------------------------------


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Defecto 1: la búsqueda no ignora mayúsculas ni tildes fuera de ASCII",
)
@pytest.mark.parametrize("query", ["TÍTULO", "TITULO"], ids=["con_tilde", "sin_tilde"])
def test_search_ignores_case_and_accents(make_task, search, query):
    """RF-09: buscar TÍTULO o TITULO encuentra una tarea que contiene «título»."""
    make_task(title="Entrega del título")

    assert search(q=query) == ["Entrega del título"]


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Defecto 2: los comodines % y _ no se escapan en la búsqueda",
)
@pytest.mark.parametrize(
    ("query", "title"),
    [("%", "Avance al 100%"), ("_", "Revisar informe_final")],
    ids=["porcentaje", "guion_bajo"],
)
def test_search_treats_wildcards_as_literal_text(make_task, search, query, title):
    """RF-09: los caracteres % y _ se buscan como texto, no como comodines."""
    make_task(title=title)
    make_task(title="Otra tarea")

    assert search(q=query) == [title]
