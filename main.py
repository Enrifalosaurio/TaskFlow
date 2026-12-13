# main.py
"""Aplicación web de TaskFlow y listado de tareas."""

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Task


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Crea las tablas antes de atender peticiones."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="TaskFlow", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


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