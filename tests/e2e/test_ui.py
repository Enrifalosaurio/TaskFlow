# tests/e2e/test_ui.py
"""Pruebas de interfaz con Playwright sobre un servidor real.

Necesitan conexión a internet: Bootstrap (CSS y JavaScript) se carga desde un
CDN, y sin él no funcionan el modal de borrado, el menú móvil ni el resaltado.
"""

import re
from datetime import date, timedelta

import pytest
from playwright.sync_api import Page, expect
from sqlalchemy import select

from models import Priority, Task

pytestmark = pytest.mark.e2e


def task_row(page: Page, title: str):
    """Devuelve la fila del listado que contiene la tarea indicada."""
    return page.get_by_role("row").filter(has_text=title)


def open_delete_modal(page: Page, title: str):
    """Pulsa Eliminar en la fila y espera a que el modal termine de abrirse."""
    task_row(page, title).get_by_role("button", name="Eliminar").click()
    dialog = page.get_by_role("dialog", name="Eliminar tarea")
    # Bootstrap da el foco al acabar la animación; antes ignora el cierre.
    expect(dialog).to_be_focused()
    expect(dialog).to_contain_text(title)
    return dialog


def test_create_task_from_form(page: Page):
    """RF-01: crear una tarea desde el formulario la muestra en el listado."""
    page.goto("/")
    page.get_by_role("main").get_by_role("link", name="Nueva tarea").click()

    page.get_by_label("Título").fill("Preparar la exposición")
    page.get_by_label("Descripción").fill("Diapositivas y guion")
    page.get_by_label("Prioridad").select_option("alta")
    page.get_by_label("Categoría").select_option("Universidad")
    page.get_by_label("Fecha límite").fill("2099-03-15")
    page.get_by_role("button", name="Guardar tarea").click()

    expect(page.get_by_role("status")).to_contain_text("Tarea creada")
    row = task_row(page, "Preparar la exposición")
    expect(row).to_be_visible()
    expect(row).to_contain_text("Universidad")
    expect(row).to_contain_text("Alta")
    expect(row).to_contain_text("15/03/2099")


def test_blank_title_shows_server_error(page: Page, db_session):
    """RF-01, RNF-02: un título de solo espacios muestra el error del servidor.

    El atributo required del navegador deja pasar los espacios, así que el
    mensaje que se ve es el de la validación en el servidor.
    """
    page.goto("/tasks/new")

    title = page.get_by_label("Título")
    title.fill("   ")
    page.get_by_role("button", name="Guardar tarea").click()

    expect(page.get_by_text("El título no puede estar vacío.")).to_be_visible()
    expect(title).to_have_class(re.compile(r"\bis-invalid\b"))
    expect(page).to_have_url(re.compile(r"/tasks/new$"))
    assert db_session.scalars(select(Task)).all() == []


def test_cancel_delete_keeps_task(page: Page, make_task, db_session):
    """RF-04: cancelar en el modal de confirmación no elimina la tarea."""
    task = make_task(title="Entregar la práctica")
    page.goto("/")
    expect(page.get_by_role("dialog")).to_have_count(0)

    dialog = open_delete_modal(page, "Entregar la práctica")
    dialog.get_by_role("button", name="Cancelar").click()

    expect(dialog).to_be_hidden()
    expect(task_row(page, "Entregar la práctica")).to_be_visible()
    db_session.expire_all()
    assert db_session.get(Task, task.id) is not None


def test_confirm_delete_removes_task(page: Page, make_task, db_session):
    """RF-04: confirmar en el modal elimina solo esa tarea y muestra la alerta."""
    make_task(title="Conservar apuntes")
    make_task(title="Entregar la práctica")
    page.goto("/")

    dialog = open_delete_modal(page, "Entregar la práctica")
    dialog.get_by_role("button", name="Eliminar tarea").click()

    expect(page.get_by_role("status")).to_contain_text("Tarea eliminada")
    expect(task_row(page, "Entregar la práctica")).to_have_count(0)
    expect(task_row(page, "Conservar apuntes")).to_be_visible()
    assert db_session.scalars(select(Task.title)).all() == ["Conservar apuntes"]


def test_complete_and_reopen_task(page: Page, make_task):
    """RF-05: el botón de la fila completa y reabre solo su tarea."""
    make_task(title="Ordenar la mesa")
    make_task(title="Repasar apuntes")
    page.goto("/")
    row = task_row(page, "Repasar apuntes")
    other = task_row(page, "Ordenar la mesa")

    row.get_by_role("button", name="Completar").click()

    expect(page.get_by_role("status")).to_contain_text("Tarea completada")
    expect(row.get_by_text("Completada", exact=True)).to_be_visible()
    expect(row.get_by_role("button", name="Reabrir")).to_be_visible()
    expect(other.get_by_text("Pendiente", exact=True)).to_be_visible()

    row.get_by_role("button", name="Reabrir").click()

    expect(page.get_by_role("status")).to_contain_text("Tarea reabierta")
    expect(row.get_by_text("Pendiente", exact=True)).to_be_visible()
    expect(row.get_by_role("button", name="Completar")).to_be_visible()
    expect(other.get_by_text("Pendiente", exact=True)).to_be_visible()


def test_filter_by_priority(page: Page, make_task):
    """RF-06: el formulario de filtros deja solo las tareas de esa prioridad."""
    make_task(title="Informe urgente", priority=Priority.ALTA)
    make_task(title="Ordenar la mesa", priority=Priority.BAJA)
    page.goto("/")
    expect(task_row(page, "Ordenar la mesa")).to_be_visible()

    page.get_by_label("Prioridad").select_option("alta")
    page.get_by_role("button", name="Aplicar filtros").click()

    expect(page).to_have_url(re.compile(r"[?&]priority=alta(&|$)"))
    expect(task_row(page, "Informe urgente")).to_be_visible()
    expect(task_row(page, "Ordenar la mesa")).to_have_count(0)
    expect(page.get_by_label("Prioridad")).to_have_value("alta")


def test_overdue_task_row_is_highlighted(page: Page, make_task):
    """RF-07: una tarea vencida se ve con la fila resaltada."""
    today = date.today()
    make_task(title="Tarea atrasada", due_date=today - timedelta(days=1))
    make_task(title="Tarea lejana", due_date=today + timedelta(days=30))
    page.goto("/")
    overdue = task_row(page, "Tarea atrasada")
    later = task_row(page, "Tarea lejana")

    expect(overdue).to_have_class(re.compile(r"\btable-danger\b"))
    expect(overdue.get_by_text("Vencida")).to_be_visible()
    expect(later).not_to_have_class(re.compile(r"\btable-danger\b"))

    # La clase debe traducirse en un color de fondo distinto en pantalla.
    normal_color = later.get_by_role("cell").first.evaluate(
        "cell => getComputedStyle(cell).backgroundColor"
    )
    expect(overdue.get_by_role("cell").first).not_to_have_css(
        "background-color", normal_color
    )


def test_mobile_list_without_horizontal_scroll(page: Page, make_task):
    """RNF-03: en un móvil, el listado no desborda la página y hay navegación.

    Se mide el documento. La tabla va en .table-responsive, que por diseño
    puede desplazarse dentro de su propio contenedor.
    """
    make_task(
        title="Preparar la presentación final del proyecto de automatización",
        description="Incluye la demostración",
        due_date=date.today(),
    )
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto("/")
    expect(page.get_by_role("table")).to_be_visible()

    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth"
        " - document.documentElement.clientWidth"
    )
    assert overflow <= 0, f"La página desborda {overflow}px en horizontal"

    navbar = page.get_by_role("navigation")
    expect(navbar).to_be_visible()
    expect(navbar.get_by_role("link", name="TaskFlow")).to_be_visible()

    stats_link = navbar.get_by_role("link", name="Estadísticas")
    expect(stats_link).to_be_hidden()
    navbar.get_by_role("button", name="Mostrar navegación").click()
    expect(stats_link).to_be_visible()
