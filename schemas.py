# schemas.py
"""Schemas Pydantic para validar formularios y presentar tareas."""

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, field_validator, model_validator
from pydantic_core import PydanticCustomError

from models import Category, Priority


class _TaskFormBase(BaseModel):
    """Campos y validaciones compartidos por los formularios de tareas."""

    title: str
    description: str | None = None
    priority: Priority = Priority.MEDIA
    category: Category = Category.PERSONAL
    due_date: date | None = None

    @model_validator(mode="before")
    @classmethod
    def require_title(cls, data: Any) -> Any:
        """Indica en español si falta el título."""
        if isinstance(data, dict) and ("title" not in data or data["title"] is None):
            raise PydanticCustomError(
                "title_required",
                "El título es obligatorio.",
            )
        return data

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, value: Any) -> str:
        """Recorta el título y comprueba que no esté vacío ni supere 200 caracteres."""
        if not isinstance(value, str):
            raise PydanticCustomError(
                "title_type",
                "El título debe ser texto.",
            )

        title = value.strip()
        if not title:
            raise PydanticCustomError(
                "title_empty",
                "El título no puede estar vacío.",
            )
        if len(title) > 200:
            raise PydanticCustomError(
                "title_too_long",
                "El título no puede superar los 200 caracteres.",
            )
        return title

    @field_validator("description", mode="before")
    @classmethod
    def validate_description(cls, value: Any) -> str | None:
        """Acepta una descripción de texto o un valor vacío."""
        if value is None or value == "":
            return None
        if not isinstance(value, str):
            raise PydanticCustomError(
                "description_type",
                "La descripción debe ser texto.",
            )
        return value

    @field_validator("priority", mode="before")
    @classmethod
    def validate_priority(cls, value: Any) -> Priority:
        """Convierte una opción válida en su Enum de prioridad."""
        if isinstance(value, Priority):
            return value
        if isinstance(value, str):
            try:
                return Priority(value)
            except ValueError:
                pass
        raise PydanticCustomError(
            "priority_invalid",
            "Selecciona una prioridad válida: alta, media o baja.",
        )

    @field_validator("category", mode="before")
    @classmethod
    def validate_category(cls, value: Any) -> Category:
        """Convierte una opción válida en su Enum de categoría."""
        if isinstance(value, Category):
            return value
        if isinstance(value, str):
            try:
                return Category(value)
            except ValueError:
                pass
        raise PydanticCustomError(
            "category_invalid",
            "Selecciona una categoría válida: Universidad, Trabajo o Personal.",
        )

    @field_validator("due_date", mode="before")
    @classmethod
    def parse_due_date(cls, value: Any) -> date | None:
        """Convierte fechas ISO y cadenas vacías en fecha o None."""
        if value is None or value == "":
            return None
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            try:
                parsed_date = date.fromisoformat(value)
            except ValueError:
                parsed_date = None
            if parsed_date is not None and parsed_date.isoformat() == value:
                return parsed_date
        raise PydanticCustomError(
            "due_date_invalid",
            "La fecha límite no es válida. Usa el formato AAAA-MM-DD.",
        )


class TaskCreate(_TaskFormBase):
    """Datos validados para crear una tarea."""


class TaskUpdate(_TaskFormBase):
    """Datos validados para actualizar una tarea."""


class TaskOut(BaseModel):
    """Datos de una tarea, validables directamente desde el modelo ORM."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    priority: Priority
    category: Category
    due_date: date | None
    completed: bool
    created_at: datetime