# tests/integration/test_export_stats.py
"""Pruebas de la exportación a CSV y de la página de estadísticas."""

import codecs
import csv
import io
import json
import re
from datetime import date, datetime, timedelta
from html.parser import HTMLParser

import pytest

from models import Category, Priority

pytestmark = pytest.mark.integration

HEADER = [
    "ID",
    "Título",
    "Descripción",
    "Categoría",
    "Prioridad",
    "Fecha límite",
    "Completada",
    "Fecha de creación",
]

CARD_TITLES = (
    "Total de tareas",
    "Completadas",
    "Pendientes",
    "Vencidas",
    "% completadas",
)


def read_csv(response) -> list[list[str]]:
    """Comprueba que la respuesta es 200 y devuelve las filas del CSV."""
    assert response.status_code == 200
    text = response.content.decode("utf-8-sig")
    return list(csv.reader(io.StringIO(text, newline=""), delimiter=";"))


class _StatsParser(HTMLParser):
    """Lee las tarjetas y los recuentos por la estructura, no por los estilos.

    Una tarjeta es un h2 seguido de su primer párrafo; un recuento, un
    elemento de lista con dos span: el nombre y un número.
    """

    def __init__(self):
        super().__init__()
        self.cards: dict[str, str] = {}
        self.counts: dict[str, int] = {}
        self._title = None
        self._spans = None
        self._text = ""

    def handle_starttag(self, tag, attrs):
        if tag in {"h2", "p", "span"}:
            self._text = ""
        elif tag == "li":
            self._spans = []

    def handle_data(self, data):
        self._text += data

    def handle_endtag(self, tag):
        text = self._text.strip()
        if tag == "h2":
            self._title = text
        elif tag == "p" and self._title:
            self.cards[self._title] = text
            self._title = None
        elif tag == "span" and self._spans is not None:
            self._spans.append(text)
        elif tag == "li":
            if len(self._spans) == 2 and self._spans[1].isdigit():
                self.counts[self._spans[0]] = int(self._spans[1])
            self._spans = None


def parse_stats(html: str) -> _StatsParser:
    """Analiza la página de estadísticas."""
    parser = _StatsParser()
    parser.feed(html)
    return parser


def card_values(html: str) -> dict[str, str]:
    """Devuelve el valor de cada tarjeta de resumen, indexado por su título."""
    cards = parse_stats(html).cards
    return {title: cards[title] for title in CARD_TITLES if title in cards}


def list_counts(html: str) -> dict[str, int]:
    """Devuelve los recuentos de las listas de prioridad y de categoría."""
    return parse_stats(html).counts


def chart_data(html: str, name: str):
    """Lee una constante del script que se pasa a Chart.js."""
    return json.loads(re.search(rf"const {name} = (.*?);", html).group(1))


# --- CSV --------------------------------------------------------------------


def test_export_headers_name_the_file_with_today(client, fixed_today):
    """RF-12: la descarga es un CSV en UTF-8 con la fecha de hoy en el nombre."""
    fixed_today(date(2026, 1, 15))

    response = client.get("/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"] == "text/csv; charset=utf-8"
    assert response.headers["content-disposition"] == (
        'attachment; filename="taskflow_tareas_2026-01-15.csv"'
    )


def test_export_without_tasks_has_bom_and_header(client):
    """RF-12: el fichero empieza por el BOM y separa la cabecera con «;»."""
    response = client.get("/export.csv")

    assert response.content.startswith(codecs.BOM_UTF8)
    assert response.content.count(codecs.BOM_UTF8) == 1
    assert response.content.decode("utf-8-sig") == ";".join(HEADER) + "\r\n"


def test_export_writes_every_field(client, make_task):
    """RF-12: cada fila lleva los datos de la tarea, con «Sí» o «No»."""
    done = make_task(
        title="Entrega",
        description="Memoria final",
        priority=Priority.ALTA,
        category=Category.UNIVERSIDAD,
        due_date=date(2026, 2, 1),
        completed=True,
    )
    pending = make_task(title="Compra")

    rows = read_csv(client.get("/export.csv"))

    assert rows[0] == HEADER
    assert [row[:7] for row in rows[1:]] == [
        [
            str(done.id),
            "Entrega",
            "Memoria final",
            "Universidad",
            "alta",
            "2026-02-01",
            "Sí",
        ],
        [str(pending.id), "Compra", "", "Personal", "media", "", "No"],
    ]
    assert [datetime.fromisoformat(row[7]) for row in rows[1:]] == [
        done.created_at,
        pending.created_at,
    ]


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        pytest.param({"status": "pending"}, ["Informe", "Compra"], id="estado"),
        pytest.param({"priority": "alta"}, ["Informe", "Acta"], id="prioridad"),
        pytest.param({"category": "Personal"}, ["Compra"], id="categoria"),
        pytest.param({"q": "informe"}, ["Informe"], id="busqueda"),
        pytest.param(
            {"status": "completed", "priority": "alta"}, ["Acta"], id="combinados"
        ),
        pytest.param({"q": "inexistente"}, [], id="sin_resultados"),
    ],
)
def test_export_respects_filters(client, make_task, params, expected):
    """RF-12, RF-06, RF-09, RF-10: el CSV respeta los filtros recibidos."""
    make_task(
        title="Informe",
        priority=Priority.ALTA,
        category=Category.TRABAJO,
        due_date=date(2026, 1, 1),
    )
    make_task(
        title="Compra",
        priority=Priority.BAJA,
        category=Category.PERSONAL,
        due_date=date(2026, 2, 1),
    )
    make_task(
        title="Acta",
        priority=Priority.ALTA,
        category=Category.TRABAJO,
        due_date=date(2026, 3, 1),
        completed=True,
    )

    rows = read_csv(client.get("/export.csv", params=params))

    assert [row[1] for row in rows[1:]] == expected


def test_export_quotes_special_characters(client, make_task):
    """RF-12: «;», comillas y saltos de línea no rompen las columnas."""
    description = 'Primero; "segundo"\nTercero'
    make_task(title="Notas", description=description)

    response = client.get("/export.csv")
    rows = read_csv(response)

    assert len(rows) == 2
    assert len(rows[1]) == len(HEADER)
    assert rows[1][2] == description
    assert ';"Primero; ""segundo""\nTercero";' in response.content.decode("utf-8-sig")


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Defecto 5: el CSV no neutraliza las fórmulas de hoja de cálculo",
)
@pytest.mark.parametrize(
    "title",
    ["=1+1", "+1+1", "-1+1", "@SUM(1)"],
    ids=["igual", "mas", "menos", "arroba"],
)
def test_export_neutralizes_formulas(client, make_task, title):
    """RF-12: un título que parece una fórmula no se exporta como tal."""
    make_task(title=title)

    rows = read_csv(client.get("/export.csv"))

    assert not rows[1][1].startswith(title[0])


# --- Estadísticas -----------------------------------------------------------


def test_stats_without_tasks(client):
    """RF-11: sin tareas todo vale cero, sin errores ni gráficos."""
    response = client.get("/stats")

    assert response.status_code == 200
    assert card_values(response.text) == {
        "Total de tareas": "0",
        "Completadas": "0",
        "Pendientes": "0",
        "Vencidas": "0",
        "% completadas": "0.0%",
    }
    assert "Todavía no tienes tareas para mostrar" in response.text
    assert "chart.js" not in response.text


def test_stats_with_known_data(client, make_task, fixed_today):
    """RF-11, RF-07: recuentos, vencidas y datos de los gráficos."""
    today = fixed_today()
    yesterday = today - timedelta(days=1)
    # Vencidas: solo las dos pendientes con fecha anterior a hoy.
    make_task(priority=Priority.ALTA, category=Category.TRABAJO, due_date=yesterday)
    make_task(
        priority=Priority.ALTA,
        category=Category.TRABAJO,
        due_date=today - timedelta(days=30),
    )
    make_task(priority=Priority.ALTA, category=Category.TRABAJO, due_date=today)
    make_task(priority=Priority.MEDIA, category=Category.UNIVERSIDAD, due_date=None)
    make_task(
        priority=Priority.MEDIA,
        category=Category.UNIVERSIDAD,
        due_date=yesterday,
        completed=True,
    )
    make_task(priority=Priority.BAJA, category=Category.PERSONAL, completed=True)

    response = client.get("/stats")

    assert response.status_code == 200
    assert card_values(response.text) == {
        "Total de tareas": "6",
        "Completadas": "2",
        "Pendientes": "4",
        "Vencidas": "2",
        "% completadas": "33.3%",
    }
    assert list_counts(response.text) == {
        "Alta": 3,
        "Media": 2,
        "Baja": 1,
        "Universidad": 2,
        "Trabajo": 3,
        "Personal": 1,
    }
    assert "chart.js" in response.text
    assert chart_data(response.text, "statusLabels") == ["Completadas", "Pendientes"]
    assert chart_data(response.text, "statusData") == [2, 4]
    assert chart_data(response.text, "priorityLabels") == ["alta", "media", "baja"]
    assert chart_data(response.text, "priorityData") == [3, 2, 1]


def test_stats_percentage_is_rounded_to_one_decimal(client, make_task):
    """RF-11: con 2 de 3 tareas completadas se redondea a 66.7 %."""
    make_task(completed=True)
    make_task(completed=True)
    make_task()

    response = client.get("/stats")

    assert card_values(response.text)["% completadas"] == "66.7%"
