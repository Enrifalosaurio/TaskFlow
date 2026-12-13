# main.py
"""Aplicación web de TaskFlow y gestión de tareas."""

import csv
import io
from contextlib import asynccontextmanager
from datetime import date, timedelta
from typing import Annotated

from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy import or_
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Category, Priority, Task
from schemas import TaskCreate, TaskUpdate


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Crea las tablas antes de atender peticiones."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="TaskFlow", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def task_not_found(request: Request):
    """Muestra una página sencilla cuando no existe la tarea solicitada."""
    return templates.TemplateResponse(
        request=request,
        name="error.html",
        context={
            "msg": None,
            "error_title": "Tarea no encontrada",
            "error_message": "La tarea solicitada no existe o ya fue eliminada.",
        },
        status_code=404,
    )


def filter_validation_message(status: str, priority: str, category: str) -> str | None:
    """Devuelve mensajes para los filtros de URL que no pertenecen a las opciones permitidas."""
    errors = []

    if status not in {"", "all", "pending", "completed"}:
        errors.append(
            "El estado no es válido. Usa all, pending o completed."
        )

    valid_priorities = {"", *(item.value for item in Priority)}
    if priority not in valid_priorities:
        errors.append("La prioridad no es válida. Usa alta, media o baja.")

    valid_categories = {"", *(item.value for item in Category)}
    if category not in valid_categories:
        errors.append(
            "La categoría no es válida. Usa Universidad, Trabajo o Personal."
        )

    return " ".join(errors) or None


def invalid_filter_response(request: Request, message: str):
    """Muestra un error legible cuando los filtros de URL no son válidos."""
    return templates.TemplateResponse(
        request=request,
        name="error.html",
        context={
            "msg": None,
            "error_title": "Filtros no válidos",
            "error_message": message,
        },
        status_code=422,
    )


def get_filtered_tasks(
    db: Session,
    status: str,
    priority: str,
    category: str,
    q: str,
) -> list[Task]:
    """Consulta las tareas aplicando los filtros del listado."""
    selected_status = status or "all"
    search_text = q.strip()

    query = db.query(Task)

    if selected_status == "pending":
        query = query.filter(Task.completed.is_(False))
    elif selected_status == "completed":
        query = query.filter(Task.completed.is_(True))

    if priority:
        query = query.filter(Task.priority == Priority(priority))

    if category:
        query = query.filter(Task.category == Category(category))

    if search_text:
        search_pattern = f"%{search_text}%"
        query = query.filter(
            or_(
                Task.title.ilike(search_pattern),
                Task.description.ilike(search_pattern),
            )
        )

    return (
        query.order_by(
            Task.due_date.is_(None),
            Task.due_date.asc(),
            Task.id.asc(),
        )
        .all()
    )


@app.get("/", name="list_tasks")
def list_tasks(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    status: str = "all",
    priority: str = "",
    category: str = "",
    q: str = "",
    msg: str | None = None,
):
    """Muestra las tareas filtradas y ordenadas por fecha límite."""
    filter_error = filter_validation_message(status, priority, category)
    if filter_error:
        return invalid_filter_response(request, filter_error)

    selected_status = status or "all"
    search_text = q.strip()
    tasks = get_filtered_tasks(db, status, priority, category, search_text)

    today = date.today()
    soon_limit = today + timedelta(days=2)
    due_status: dict[int, str] = {}

    for task in tasks:
        if task.completed or task.due_date is None:
            continue
        if task.due_date < today:
            due_status[task.id] = "overdue"
        elif task.due_date <= soon_limit:
            due_status[task.id] = "soon"

    filters_active = (
        selected_status != "all"
        or bool(priority)
        or bool(category)
        or bool(search_text)
    )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "tasks": tasks,
            "msg": msg,
            "status": selected_status,
            "priority": priority,
            "category": category,
            "q": search_text,
            "priorities": list(Priority),
            "categories": list(Category),
            "due_status": due_status,
            "filters_active": filters_active,
        },
    )


@app.get("/export.csv", name="export_tasks")
def export_tasks(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    status: str = "all",
    priority: str = "",
    category: str = "",
    q: str = "",
):
    """Descarga en CSV las tareas que coinciden con los filtros recibidos."""
    filter_error = filter_validation_message(status, priority, category)
    if filter_error:
        return invalid_filter_response(request, filter_error)

    tasks = get_filtered_tasks(db, status, priority, category, q)

    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter=";", lineterminator="\r\n")
    writer.writerow(
        [
            "ID",
            "Título",
            "Descripción",
            "Categoría",
            "Prioridad",
            "Fecha límite",
            "Completada",
            "Fecha de creación",
        ]
    )

    for task in tasks:
        writer.writerow(
            [
                task.id,
                task.title,
                task.description or "",
                task.category.value,
                task.priority.value,
                task.due_date.isoformat() if task.due_date else "",
                "Sí" if task.completed else "No",
                task.created_at.isoformat(),
            ]
        )

    filename = f"taskflow_tareas_{date.today().isoformat()}.csv"
    return Response(
        content=output.getvalue().encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/stats", name="task_stats")
def task_stats(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    """Calcula y muestra estadísticas de todas las tareas."""
    tasks = db.query(Task).all()
    total_tasks = len(tasks)
    completed_tasks = sum(task.completed for task in tasks)
    pending_tasks = total_tasks - completed_tasks
    today = date.today()

    overdue_tasks = sum(
        not task.completed and task.due_date is not None and task.due_date < today
        for task in tasks
    )

    completion_percentage = (
        round(completed_tasks / total_tasks * 100, 1) if total_tasks else 0
    )

    priority_counts = {priority.value: 0 for priority in Priority}
    category_counts = {category.value: 0 for category in Category}

    for task in tasks:
        priority_counts[task.priority.value] += 1
        category_counts[task.category.value] += 1

    return templates.TemplateResponse(
        request=request,
        name="stats.html",
        context={
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "overdue_tasks": overdue_tasks,
            "completion_percentage": completion_percentage,
            "priority_counts": priority_counts,
            "category_counts": category_counts,
            "status_chart_labels": ["Completadas", "Pendientes"],
            "status_chart_data": [completed_tasks, pending_tasks],
            "priority_chart_labels": list(priority_counts.keys()),
            "priority_chart_data": list(priority_counts.values()),
        },
    )


@app.get("/tasks/new", name="new_task")
def new_task(request: Request):
    """Muestra el formulario para crear una tarea."""
    return templates.TemplateResponse(
        request=request,
        name="form.html",
        context={
            "form_title": "Nueva tarea",
            "action_url": "/tasks/new",
            "form_data": {
                "title": "",
                "description": "",
                "priority": "media",
                "category": "Personal",
                "due_date": "",
            },
            "errors": {},
        },
    )


@app.post("/tasks/new", name="create_task")
def create_task(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    title: Annotated[str | None, Form()] = None,
    description: Annotated[str | None, Form()] = None,
    priority: Annotated[str | None, Form()] = None,
    category: Annotated[str | None, Form()] = None,
    due_date: Annotated[str | None, Form()] = None,
):
    """Valida los datos del formulario y crea una tarea."""
    form_data = {
        "title": title,
        "description": description,
        "priority": priority,
        "category": category,
        "due_date": due_date,
    }

    try:
        task_data = TaskCreate.model_validate(form_data)
    except ValidationError as exc:
        errors: dict[str, str] = {}
        valid_fields = {"title", "description", "priority", "category", "due_date"}

        for error in exc.errors():
            location = error["loc"]
            field = str(location[0]) if location else "title"
            if field in valid_fields and field not in errors:
                errors[field] = error["msg"]

        return templates.TemplateResponse(
            request=request,
            name="form.html",
            context={
                "form_title": "Nueva tarea",
                "action_url": "/tasks/new",
                "form_data": form_data,
                "errors": errors,
            },
            status_code=422,
        )

    db.add(Task(**task_data.model_dump()))
    db.commit()

    return RedirectResponse(url="/?msg=Tarea%20creada", status_code=303)


@app.get("/tasks/{task_id}/edit", name="edit_task")
def edit_task(
    task_id: int,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    """Muestra el formulario con los datos actuales de la tarea."""
    task = db.get(Task, task_id)
    if task is None:
        return task_not_found(request)

    return templates.TemplateResponse(
        request=request,
        name="form.html",
        context={
            "form_title": "Editar tarea",
            "action_url": f"/tasks/{task_id}/edit",
            "form_data": {
                "title": task.title,
                "description": task.description or "",
                "priority": task.priority.value,
                "category": task.category.value,
                "due_date": task.due_date.isoformat() if task.due_date else "",
            },
            "errors": {},
        },
    )


@app.post("/tasks/{task_id}/edit", name="update_task")
def update_task(
    task_id: int,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    title: Annotated[str | None, Form()] = None,
    description: Annotated[str | None, Form()] = None,
    priority: Annotated[str | None, Form()] = None,
    category: Annotated[str | None, Form()] = None,
    due_date: Annotated[str | None, Form()] = None,
):
    """Valida y guarda los cambios de una tarea existente."""
    task = db.get(Task, task_id)
    if task is None:
        return task_not_found(request)

    form_data = {
        "title": title,
        "description": description,
        "priority": priority,
        "category": category,
        "due_date": due_date,
    }

    try:
        task_data = TaskUpdate.model_validate(form_data)
    except ValidationError as exc:
        errors: dict[str, str] = {}
        valid_fields = {"title", "description", "priority", "category", "due_date"}

        for error in exc.errors():
            location = error["loc"]
            field = str(location[0]) if location else "title"
            if field in valid_fields and field not in errors:
                errors[field] = error["msg"]

        return templates.TemplateResponse(
            request=request,
            name="form.html",
            context={
                "form_title": "Editar tarea",
                "action_url": f"/tasks/{task_id}/edit",
                "form_data": form_data,
                "errors": errors,
            },
            status_code=422,
        )

    for field, value in task_data.model_dump().items():
        setattr(task, field, value)

    db.commit()
    return RedirectResponse(url="/?msg=Tarea%20actualizada", status_code=303)


@app.post("/tasks/{task_id}/delete", name="delete_task")
def delete_task(
    task_id: int,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    """Elimina una tarea existente."""
    task = db.get(Task, task_id)
    if task is None:
        return task_not_found(request)

    db.delete(task)
    db.commit()
    return RedirectResponse(url="/?msg=Tarea%20eliminada", status_code=303)


@app.post("/tasks/{task_id}/toggle", name="toggle_task")
def toggle_task(
    task_id: int,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    """Alterna el estado de una tarea entre pendiente y completada."""
    task = db.get(Task, task_id)
    if task is None:
        return task_not_found(request)

    task.completed = not task.completed
    message = "Tarea completada" if task.completed else "Tarea reabierta"
    db.commit()

    return RedirectResponse(
        url=f"/?msg={message.replace(' ', '%20')}",
        status_code=303,
    )