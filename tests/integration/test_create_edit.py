# tests/integration/test_create_edit.py
"""Pruebas de las rutas para crear y editar tareas."""

from datetime import date
from html.parser import HTMLParser

import pytest
from sqlalchemy import select

from models import Category, Priority, Task

pytestmark = pytest.mark.integration

HUGE_ID = "99999999999999999999"
MISSING_ID = 999

VALID_FORM = {
    "title": "Entregar la memoria",
    "description": "Incluir las capturas",
    "priority": "alta",
    "category": "Universidad",
    "due_date": "2026-03-15",
}


class _FormParser(HTMLParser):
    """Recoge los valores del formulario de tareas y sus mensajes de error."""

    def __init__(self):
        super().__init__()
        self.values: dict[str, str] = {}
        self.errors: dict[str, str] = {}
        self._select = None
        self._text_target = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        element_id = attributes.get("id", "")

        if tag == "input":
            self.values[attributes["name"]] = attributes.get("value", "")
        elif tag == "textarea":
            self.values[attributes["name"]] = ""
            self._text_target = (self.values, attributes["name"])
        elif tag == "select":
            self._select = attributes["name"]
        elif tag == "option" and "selected" in attributes:
            self.values[self._select] = attributes["value"]
        elif tag == "div" and element_id.endswith("-error"):
            field = element_id.removesuffix("-error").replace("-", "_")
            self.errors[field] = ""
            self._text_target = (self.errors, field)

    def handle_endtag(self, tag):
        if tag in {"textarea", "div"}:
            self._text_target = None

    def handle_data(self, data):
        if self._text_target:
            target, key = self._text_target
            target[key] += data


def parse_form(html: str) -> _FormParser:
    """Devuelve los valores y errores del formulario de una respuesta.

    Un desplegable sin ninguna opción marcada no aparece en values.
    """
    parser = _FormParser()
    parser.feed(html)
    return parser


def snapshot(db_session) -> list[tuple]:
    """Lee de nuevo la base de datos y devuelve todas las tareas como tuplas."""
    db_session.expire_all()
    tasks = db_session.scalars(select(Task).order_by(Task.id)).all()
    return [
        (
            task.id,
            task.title,
            task.description,
            task.priority,
            task.category,
            task.due_date,
            task.completed,
            task.created_at,
        )
        for task in tasks
    ]


def assert_not_found_page(response):
    """Comprueba que la respuesta es la página de error de tarea no encontrada."""
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("text/html")
    assert "Tarea no encontrada" in response.text
    assert "La tarea solicitada no existe o ya fue eliminada." in response.text


# --- Formularios ------------------------------------------------------------


def test_new_task_form_has_default_values(client):
    """RF-01: el formulario de alta sale vacío, con prioridad media y Personal."""
    response = client.get("/tasks/new")

    assert response.status_code == 200
    assert 'action="/tasks/new"' in response.text
    form = parse_form(response.text)
    assert form.values == {
        "title": "",
        "description": "",
        "priority": "media",
        "category": "Personal",
        "due_date": "",
    }
    assert form.errors == {}


@pytest.mark.parametrize(
    ("description", "due_date", "expected_description", "expected_due_date"),
    [
        ("Repasar el tema 3", date(2026, 5, 20), "Repasar el tema 3", "2026-05-20"),
        (None, None, "", ""),
    ],
    ids=["con_descripcion_y_fecha", "sin_descripcion_ni_fecha"],
)
def test_edit_form_shows_current_values(
    client, make_task, description, due_date, expected_description, expected_due_date
):
    """RF-03: el formulario de edición muestra los valores actuales de la tarea."""
    task = make_task(
        title="Preparar examen",
        description=description,
        priority=Priority.BAJA,
        category=Category.TRABAJO,
        due_date=due_date,
    )

    response = client.get(f"/tasks/{task.id}/edit")

    assert response.status_code == 200
    assert f'action="/tasks/{task.id}/edit"' in response.text
    assert parse_form(response.text).values == {
        "title": "Preparar examen",
        "description": expected_description,
        "priority": "baja",
        "category": "Trabajo",
        "due_date": expected_due_date,
    }


# --- Envíos válidos ---------------------------------------------------------


@pytest.mark.parametrize("category", list(Category), ids=lambda item: item.value)
def test_create_saves_task_and_redirects(client, db_session, category):
    """RF-01, RF-10: un alta válida guarda la tarea y redirige con su mensaje."""
    response = client.post(
        "/tasks/new",
        data={**VALID_FORM, "category": category.value},
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert response.headers["location"] == "/?msg=Tarea%20creada"
    db_session.expire_all()
    task = db_session.scalars(select(Task)).one()
    assert task.title == "Entregar la memoria"
    assert task.description == "Incluir las capturas"
    assert task.priority == Priority.ALTA
    assert task.category == category
    assert task.due_date == date(2026, 3, 15)
    assert task.completed is False


@pytest.mark.parametrize("category", list(Category), ids=lambda item: item.value)
def test_edit_updates_same_task_and_redirects(
    client, db_session, make_task, category
):
    """RF-03, RF-10: editar modifica solo esa tarea, sin cambiar id ni estado."""
    task = make_task(title="Original", completed=True)
    make_task(title="Otra tarea")
    original, other = snapshot(db_session)

    response = client.post(
        f"/tasks/{task.id}/edit",
        data={**VALID_FORM, "category": category.value},
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert response.headers["location"] == "/?msg=Tarea%20actualizada"
    updated, untouched = snapshot(db_session)
    task_id, *_, completed, created_at = original
    assert updated == (
        task_id,
        "Entregar la memoria",
        "Incluir las capturas",
        Priority.ALTA,
        category,
        date(2026, 3, 15),
        completed,
        created_at,
    )
    assert untouched == other


# --- Envíos inválidos -------------------------------------------------------

# Cada caso indica los campos que cambian respecto a VALID_FORM (None quita el
# campo del envío), el campo que debe mostrar el error y su mensaje.
INVALID_CASES = [
    # FastAPI trata "" como campo ausente, así que el mensaje es el de «falta».
    pytest.param(
        {"title": ""},
        "title",
        "El título es obligatorio.",
        id="titulo_vacio",
    ),
    pytest.param(
        {"title": "   "},
        "title",
        "El título no puede estar vacío.",
        id="titulo_solo_espacios",
    ),
    pytest.param(
        {"title": "a" * 201},
        "title",
        "El título no puede superar los 200 caracteres.",
        id="titulo_201_caracteres",
    ),
    pytest.param(
        {"due_date": "31/12/2026"},
        "due_date",
        "La fecha límite no es válida. Usa el formato AAAA-MM-DD.",
        id="fecha_formato_incorrecto",
    ),
    pytest.param(
        {"due_date": "2026-02-30"},
        "due_date",
        "La fecha límite no es válida. Usa el formato AAAA-MM-DD.",
        id="fecha_inexistente",
    ),
    pytest.param(
        {"priority": None},
        "priority",
        "Selecciona una prioridad válida: alta, media o baja.",
        id="prioridad_ausente",
    ),
    pytest.param(
        {"category": None},
        "category",
        "Selecciona una categoría válida: Universidad, Trabajo o Personal.",
        id="categoria_ausente",
    ),
]


@pytest.mark.parametrize("route", ["crear", "editar"])
@pytest.mark.parametrize(("changes", "field", "message"), INVALID_CASES)
def test_invalid_form_shows_error_and_keeps_values(
    client, db_session, make_task, route, changes, field, message
):
    """RNF-02: un envío inválido da 422, conserva los datos y no toca la BD."""
    task = make_task(title="Original")
    url = "/tasks/new" if route == "crear" else f"/tasks/{task.id}/edit"
    data = {
        name: value
        for name, value in {**VALID_FORM, **changes}.items()
        if value is not None
    }
    before = snapshot(db_session)

    response = client.post(url, data=data, follow_redirects=False)

    assert response.status_code == 422
    assert f'action="{url}"' in response.text
    form = parse_form(response.text)
    assert form.errors == {field: message}
    # Un campo vacío o ausente se repinta vacío; un desplegable, sin selección.
    for name in VALID_FORM:
        assert form.values.get(name, "") == data.get(name, ""), name
    assert snapshot(db_session) == before


# --- Id inexistente ---------------------------------------------------------


@pytest.mark.parametrize(
    ("method", "data"),
    [
        ("GET", None),
        ("POST", VALID_FORM),
        ("POST", {**VALID_FORM, "title": "", "due_date": "mal"}),
    ],
    ids=["get", "post_valido", "post_invalido"],
)
def test_edit_missing_task_returns_404(client, db_session, make_task, method, data):
    """RF-03, RNF-02: editar un id inexistente da 404, incluso con datos inválidos."""
    make_task(title="Original")
    before = snapshot(db_session)

    response = client.request(
        method, f"/tasks/{MISSING_ID}/edit", data=data, follow_redirects=False
    )

    assert_not_found_page(response)
    assert snapshot(db_session) == before


# --- Defectos conocidos -----------------------------------------------------


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Defecto 3: un id de más de 64 bits provoca un error 500",
)
@pytest.mark.parametrize(
    ("method", "data"),
    [("GET", None), ("POST", VALID_FORM)],
    ids=["get", "post"],
)
def test_edit_with_huge_id_returns_404(lenient_client, method, data):
    """RF-03, RNF-02: un id enorme en editar muestra la página de no encontrada."""
    response = lenient_client.request(
        method, f"/tasks/{HUGE_ID}/edit", data=data, follow_redirects=False
    )

    assert_not_found_page(response)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Defecto 4: un id no numérico devuelve el JSON 422 de FastAPI",
)
def test_edit_with_non_numeric_id_returns_404(client):
    """RF-03, RNF-02: un id no numérico muestra la página de no encontrada."""
    response = client.get("/tasks/abc/edit")

    assert_not_found_page(response)
