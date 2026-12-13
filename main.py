# main.py
"""Aplicación web de TaskFlow y gestión de tareas."""

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Task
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


@app.get("/", name="list_tasks")
def list_tasks(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    msg: str | None = None,
):
    """Muestra las tareas ordenadas por fecha, dejando las que no tienen fecha al final."""
    tasks = (
        db.query(Task)
        .order_by(
            Task.due_date.is_(None),
            Task.due_date.asc(),
            Task.id.asc(),
        )
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"tasks": tasks, "msg": msg},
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