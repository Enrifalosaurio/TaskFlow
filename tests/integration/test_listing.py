# tests/integration/test_listing.py
"""Pruebas del listado: orden, filtros, búsqueda, resaltado y mensajes."""

import csv
import io
import re
from datetime import date, timedelta
from html import unescape
from typing import NamedTuple

import pytest
from sqlalchemy import select

from models import Category, Priority, Task

pytestmark = pytest.mark.integration

STATUS_ERROR = "El estado no es válido. Usa all, pending o completed."
PRIORITY_ERROR = "La prioridad no es válida. Usa alta, media o baja."
CATEGORY_ERROR = "La categoría no es válida. Usa Universidad, Trabajo o Personal."
NO_MATCHES = "No hay tareas que coincidan con los filtros"


class Row(NamedTuple):
    """Fila de la tabla de tareas."""

    title: str
    attributes: str
    html: str


def table_rows(html: str) -> list[Row]:
    """Devuelve las filas del cuerpo de la tabla, en el orden en que aparecen.

    Se limita al tbody porque los modales de borrado repiten los títulos.
    """
    body = re.search(r"<tbody>(.*?)</tbody>", html, re.DOTALL)
    if body is None:
        return []

    rows = []
    for attributes, content in re.findall(
        r"<tr([^>]*)>(.*?)</tr>", body.group(1), re.DOTALL
    ):
        title = re.search(r'<th scope="row"[^>]*>(.*?)</th>', content, re.DOTALL)
        rows.append(Row(title.group(1).strip(), attributes.strip(), content))
    return rows


def titles(response) -> list[str]:
    """Comprueba que el listado responde 200 y devuelve sus títulos en orden."""
    assert response.status_code == 200
    return [row.title for row in table_rows(response.text)]


def highlight_classes(row: Row) -> set[str]:
    """Devuelve las clases de aviso de fecha que tiene la fila."""
    match = re.search(r'class="([^"]*)"', row.attributes)
    classes = set(match.group(1).split()) if match else set()
    return classes & {"table-danger", "table-warning"}


def assert_not_highlighted(row: Row):
    """Comprueba que la fila no tiene color de aviso ni insignias de fecha."""
    assert "table-danger" not in row.attributes
    assert "table-warning" not in row.attributes
    assert "Vencida" not in row.html
    assert "Vence pronto" not in row.html


@pytest.fixture
def sample_tasks(make_task):
    """Cuatro tareas que se distinguen por estado, prioridad, categoría y texto."""
    make_task(
        title="Informe",
        priority=Priority.ALTA,
        category=Category.TRABAJO,
        due_date=date(2026, 1, 1),
    )
    make_task(
        title="Examen",
        priority=Priority.ALTA,
        category=Category.UNIVERSIDAD,
        due_date=date(2026, 2, 1),
    )
    make_task(
        title="Compra",
        description="Leche para el informe",
        priority=Priority.BAJA,
        category=Category.PERSONAL,
        due_date=date(2026, 3, 1),
    )
    make_task(
        title="Acta",
        priority=Priority.MEDIA,
        category=Category.TRABAJO,
        due_date=date(2026, 4, 1),
        completed=True,
    )


# --- Orden ------------------------------------------------------------------


def test_list_is_sorted_by_due_date_with_undated_last(client, make_task):
    """RF-02: el HTML lista por fecha límite y deja al final las tareas sin fecha."""
    make_task(title="Sin fecha", due_date=None)
    make_task(title="Marzo", due_date=date(2026, 3, 1))
    make_task(title="Enero", due_date=date(2026, 1, 1))
    make_task(title="Febrero", due_date=date(2026, 2, 1))

    response = client.get("/")

    assert titles(response) == ["Enero", "Febrero", "Marzo", "Sin fecha"]


# --- Filtros y búsqueda -----------------------------------------------------


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        pytest.param({}, ["Informe", "Examen", "Compra", "Acta"], id="sin_filtros"),
        pytest.param(
            {"status": ""}, ["Informe", "Examen", "Compra", "Acta"], id="estado_vacio"
        ),
        pytest.param(
            {"status": "pending"}, ["Informe", "Examen", "Compra"], id="pendientes"
        ),
        pytest.param({"status": "completed"}, ["Acta"], id="completadas"),
        pytest.param({"priority": "alta"}, ["Informe", "Examen"], id="prioridad"),
        pytest.param({"category": "Trabajo"}, ["Informe", "Acta"], id="categoria"),
        pytest.param({"q": "INFORME"}, ["Informe", "Compra"], id="busqueda"),
        pytest.param(
            {"priority": "alta", "category": "Universidad"},
            ["Examen"],
            id="prioridad_y_categoria",
        ),
        pytest.param(
            {"status": "pending", "q": "informe", "category": "Personal"},
            ["Compra"],
            id="estado_categoria_y_busqueda",
        ),
        pytest.param(
            {
                "status": "pending",
                "priority": "alta",
                "category": "Trabajo",
                "q": "informe",
            },
            ["Informe"],
            id="todos_los_filtros",
        ),
    ],
)
def test_query_string_filters_the_list(client, sample_tasks, params, expected):
    """RF-06, RF-09, RF-10: los filtros de la URL, solos o juntos, acotan la lista."""
    response = client.get("/", params=params)

    assert titles(response) == expected


def test_filters_without_matches_show_empty_state(client, sample_tasks):
    """RF-06: si ningún resultado coincide se avisa de que es por los filtros."""
    response = client.get("/", params={"q": "inexistente"})

    assert titles(response) == []
    assert NO_MATCHES in response.text


def test_export_link_keeps_active_filters(client, make_task):
    """RF-12, RF-06, RF-09: «Exportar CSV» descarga lo que muestran los filtros."""
    # Cada tarea descartada incumple un solo filtro: si el enlace perdiera
    # alguno, aparecería en el fichero.
    matching = {"priority": Priority.ALTA, "category": Category.TRABAJO}
    title = "Informe & anexo"
    make_task(title=title, **matching)
    make_task(title=f"{title} hecho", completed=True, **matching)
    make_task(title=f"{title} bajo", **{**matching, "priority": Priority.BAJA})
    make_task(title=f"{title} propio", **{**matching, "category": Category.PERSONAL})
    make_task(title="Informe suelto", **matching)

    page = client.get(
        "/",
        params={
            "status": "pending",
            "priority": "alta",
            "category": "Trabajo",
            "q": "& anexo",
        },
    )
    link = re.search(r'href="(/export\.csv[^"]*)"', page.text)
    response = client.get(unescape(link.group(1)))

    assert response.status_code == 200
    text = response.content.decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(text, newline=""), delimiter=";"))
    assert [row[1] for row in rows[1:]] == [title]


# --- Filtros no válidos -----------------------------------------------------


@pytest.mark.parametrize("path", ["/", "/export.csv"], ids=["listado", "csv"])
@pytest.mark.parametrize(
    ("params", "message"),
    [
        pytest.param({"status": "ALL"}, STATUS_ERROR, id="estado"),
        pytest.param({"priority": "urgente"}, PRIORITY_ERROR, id="prioridad"),
        pytest.param({"category": "personal"}, CATEGORY_ERROR, id="categoria"),
        pytest.param(
            {"status": "x", "priority": "x", "category": "x"},
            f"{STATUS_ERROR} {PRIORITY_ERROR} {CATEGORY_ERROR}",
            id="los_tres",
        ),
    ],
)
def test_invalid_filter_shows_error_page(client, sample_tasks, path, params, message):
    """RNF-02, RF-06, RF-12: un filtro manipulado da 422 con la página de error."""
    response = client.get(path, params=params)

    assert response.status_code == 422
    assert response.headers["content-type"].startswith("text/html")
    assert "content-disposition" not in response.headers
    assert "Filtros no válidos" in response.text
    assert message in response.text


# --- Vencidas y próximas ----------------------------------------------------


@pytest.mark.parametrize(
    ("days", "css_class", "badge"),
    [
        pytest.param(-1, "table-danger", "Vencida", id="ayer"),
        pytest.param(0, "table-warning", "Vence pronto", id="hoy"),
        pytest.param(2, "table-warning", "Vence pronto", id="hoy_mas_2"),
    ],
)
def test_pending_task_is_highlighted(
    client, make_task, fixed_today, days, css_class, badge
):
    """RF-07: se resaltan las vencidas y las que vencen hasta dentro de dos días."""
    today = fixed_today()
    make_task(title="Con fecha", due_date=today + timedelta(days=days))

    (row,) = table_rows(client.get("/").text)

    assert highlight_classes(row) == {css_class}
    assert badge in row.html


@pytest.mark.parametrize(
    ("days", "completed"),
    [
        pytest.param(3, False, id="hoy_mas_3"),
        pytest.param(None, False, id="sin_fecha"),
        pytest.param(-1, True, id="completada_ayer"),
        pytest.param(0, True, id="completada_hoy"),
        pytest.param(2, True, id="completada_hoy_mas_2"),
        pytest.param(None, True, id="completada_sin_fecha"),
    ],
)
def test_task_is_not_highlighted(client, make_task, fixed_today, days, completed):
    """RF-07: no se resaltan las lejanas, las sin fecha ni las completadas."""
    today = fixed_today()
    due_date = None if days is None else today + timedelta(days=days)
    make_task(title="Con fecha", due_date=due_date, completed=completed)

    (row,) = table_rows(client.get("/").text)

    assert_not_highlighted(row)


# --- Mensajes ---------------------------------------------------------------


def test_msg_parameter_is_shown_in_alert(client):
    """RNF-02: el texto de ?msg= se muestra en la alerta de la página."""
    response = client.get("/", params={"msg": "Tarea creada"})

    alert = re.search(r'role="status">(.*?)<button', response.text, re.DOTALL)
    assert alert.group(1).strip() == "Tarea creada"


def test_msg_parameter_is_escaped(client):
    """RNF-02: un script en ?msg= sale escapado y no se ejecuta.

    Posible defecto 6 del plan: no hay XSS, pero el texto es libre, así que un
    enlace preparado puede suplantar un mensaje de la propia aplicación (por
    ejemplo, /?msg=Tu%20cuenta%20ha%20sido%20bloqueada). Se documenta como
    limitación conocida.
    """
    payload = "<script>alert(1)</script>"

    response = client.get("/", params={"msg": payload})

    assert response.status_code == 200
    assert payload not in response.text
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in response.text


# --- Fechas pasadas ---------------------------------------------------------


def test_past_due_date_is_accepted(client, db_session, fixed_today):
    """RF-01, RF-07: se puede crear una tarea con la fecha límite ya pasada.

    Posible defecto 8 del plan: los requisitos no lo prohíben, así que se
    documenta como comportamiento aceptado; la tarea nace marcada como vencida.
    """
    yesterday = fixed_today() - timedelta(days=1)

    response = client.post(
        "/tasks/new",
        data={
            "title": "Atrasada",
            "priority": "media",
            "category": "Personal",
            "due_date": yesterday.isoformat(),
        },
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert db_session.scalars(select(Task)).one().due_date == yesterday
    (row,) = table_rows(client.get("/").text)
    assert highlight_classes(row) == {"table-danger"}
    assert "Vencida" in row.html
