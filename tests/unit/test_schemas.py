# tests/unit/test_schemas.py
"""Pruebas unitarias de la validación de TaskCreate y TaskUpdate."""

from datetime import date, datetime

import pytest
from pydantic import ValidationError

from models import Category, Priority
from schemas import TaskCreate, TaskUpdate

pytestmark = pytest.mark.unit

TITLE_REQUIRED = "El título es obligatorio."
TITLE_TYPE = "El título debe ser texto."
TITLE_EMPTY = "El título no puede estar vacío."
TITLE_TOO_LONG = "El título no puede superar los 200 caracteres."
DESCRIPTION_TYPE = "La descripción debe ser texto."
PRIORITY_INVALID = "Selecciona una prioridad válida: alta, media o baja."
CATEGORY_INVALID = "Selecciona una categoría válida: Universidad, Trabajo o Personal."
DUE_DATE_INVALID = "La fecha límite no es válida. Usa el formato AAAA-MM-DD."


@pytest.fixture(params=[TaskCreate, TaskUpdate], ids=lambda cls: cls.__name__)
def schema(request):
    """Cada test que la usa se ejecuta con TaskCreate y con TaskUpdate."""
    return request.param


def validation_errors(schema, **data):
    """Valida los datos, exige que fallen y devuelve todos los (campo, mensaje)."""
    with pytest.raises(ValidationError) as exc_info:
        schema(**data)
    return [(error["loc"], error["msg"]) for error in exc_info.value.errors()]


# --- Título -----------------------------------------------------------------


@pytest.mark.parametrize(
    "data",
    [{}, {"title": None}],
    ids=["ausente", "none"],
)
def test_missing_title_is_required(schema, data):
    """RF-01, RF-03, RNF-02: sin título se indica que es obligatorio."""
    assert validation_errors(schema, **data) == [((), TITLE_REQUIRED)]


@pytest.mark.parametrize(
    ("title", "message"),
    [
        ("", TITLE_EMPTY),
        ("   ", TITLE_EMPTY),
        (123, TITLE_TYPE),
        ("a" * 201, TITLE_TOO_LONG),
    ],
    ids=["vacio", "solo_espacios", "no_texto", "201_caracteres"],
)
def test_invalid_title_is_rejected(schema, title, message):
    """RF-01, RF-03, RNF-02: un título no válido muestra su mensaje en español."""
    assert validation_errors(schema, title=title) == [(("title",), message)]


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("  Entregar práctica  ", "Entregar práctica"),
        ("a" * 200, "a" * 200),
        ("   " + "a" * 200 + "   ", "a" * 200),
        ("ñ" * 200, "ñ" * 200),
    ],
    ids=[
        "con_espacios_alrededor",
        "200_caracteres",
        "200_mas_espacios",
        "200_caracteres_no_ascii",
    ],
)
def test_valid_title_is_trimmed(schema, title, expected):
    """RF-01, RF-03: el título se recorta y admite hasta 200 caracteres."""
    assert schema(title=title).title == expected


# --- Prioridad y categoría --------------------------------------------------


def test_priority_and_category_have_defaults(schema):
    """RF-01, RF-10: sin prioridad ni categoría se usan media y Personal."""
    task = schema(title="Tarea")

    assert task.priority is Priority.MEDIA
    assert task.category is Category.PERSONAL


@pytest.mark.parametrize("priority", list(Priority), ids=lambda item: item.value)
def test_valid_priority(schema, priority):
    """RF-01, RF-03: cada prioridad se admite como texto y como Enum."""
    assert schema(title="Tarea", priority=priority.value).priority is priority
    assert schema(title="Tarea", priority=priority).priority is priority


@pytest.mark.parametrize(
    "priority",
    ["urgente", "Alta", "", None, 123],
    ids=["desconocida", "mayusculas", "vacia", "none", "no_texto"],
)
def test_invalid_priority_is_rejected(schema, priority):
    """RF-01, RF-03, RNF-02: una prioridad no válida muestra su mensaje."""
    errors = validation_errors(schema, title="Tarea", priority=priority)

    assert errors == [(("priority",), PRIORITY_INVALID)]


@pytest.mark.parametrize("category", list(Category), ids=lambda item: item.value)
def test_valid_category(schema, category):
    """RF-10: cada categoría se admite como texto y como Enum."""
    assert schema(title="Tarea", category=category.value).category is category
    assert schema(title="Tarea", category=category).category is category


@pytest.mark.parametrize(
    "category",
    ["Ocio", "personal", "", None, 123],
    ids=["desconocida", "minusculas", "vacia", "none", "no_texto"],
)
def test_invalid_category_is_rejected(schema, category):
    """RF-10, RNF-02: una categoría no válida muestra su mensaje."""
    errors = validation_errors(schema, title="Tarea", category=category)

    assert errors == [(("category",), CATEGORY_INVALID)]


# --- Fecha límite -----------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("2026-12-31", date(2026, 12, 31)),
        (date(2026, 12, 31), date(2026, 12, 31)),
        (datetime(2026, 12, 31, 23, 59), date(2026, 12, 31)),
        ("", None),
        (None, None),
    ],
    ids=["texto_iso", "date", "datetime", "vacia", "none"],
)
def test_valid_due_date(schema, value, expected):
    """RF-01, RF-03: la fecha se convierte en date, o en None si está vacía."""
    due_date = schema(title="Tarea", due_date=value).due_date

    assert due_date == expected
    # datetime es subclase de date: se comprueba que no quede la hora.
    assert type(due_date) is type(expected)


@pytest.mark.parametrize(
    "value",
    ["2026-02-30", "31/12/2026", "2026-1-5", "20261231", 123],
    ids=[
        "dia_inexistente",
        "formato_dd_mm_aaaa",
        "sin_ceros",
        "sin_guiones",
        "no_texto",
    ],
)
def test_invalid_due_date_is_rejected(schema, value):
    """RF-01, RF-03, RNF-02: una fecha no válida muestra su mensaje."""
    errors = validation_errors(schema, title="Tarea", due_date=value)

    assert errors == [(("due_date",), DUE_DATE_INVALID)]


# --- Descripción ------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Repasar el tema 3", "Repasar el tema 3"),
        ("", None),
        (None, None),
    ],
    ids=["texto", "vacia", "none"],
)
def test_valid_description(schema, value, expected):
    """RF-01, RF-03: la descripción es opcional y vacía equivale a None."""
    assert schema(title="Tarea", description=value).description == expected


def test_non_text_description_is_rejected(schema):
    """RF-01, RF-03, RNF-02: una descripción que no es texto se rechaza."""
    errors = validation_errors(schema, title="Tarea", description=123)

    assert errors == [(("description",), DESCRIPTION_TYPE)]


def test_blank_description_is_kept_as_is(schema):
    """RF-01, RF-03: posible defecto 7, una descripción de espacios no se recorta."""
    assert schema(title="Tarea", description="   ").description == "   "


# --- Errores combinados -----------------------------------------------------


@pytest.mark.parametrize(
    "data",
    [{}, {"title": None}],
    ids=["ausente", "none"],
)
def test_missing_title_hides_other_errors(schema, data):
    """RF-01, RF-03, RNF-02: si falta el título solo se informa de ese error."""
    errors = validation_errors(schema, due_date="31/12/2026", **data)

    assert errors == [((), TITLE_REQUIRED)]


@pytest.mark.parametrize("title", ["", "   "], ids=["vacio", "solo_espacios"])
def test_empty_title_reports_other_errors_too(schema, title):
    """RF-01, RF-03, RNF-02: con título vacío se informa de un error por campo."""
    errors = validation_errors(schema, title=title, due_date="31/12/2026")

    assert errors == [
        (("title",), TITLE_EMPTY),
        (("due_date",), DUE_DATE_INVALID),
    ]
