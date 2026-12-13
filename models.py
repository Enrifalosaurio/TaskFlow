# models.py
"""Modelos y opciones reutilizables para las tareas de TaskFlow."""

from datetime import date, datetime
from enum import Enum

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum as SAEnum,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Priority(str, Enum):
    """Opciones permitidas para la prioridad de una tarea."""

    ALTA = "alta"
    MEDIA = "media"
    BAJA = "baja"


class Category(str, Enum):
    """Opciones permitidas para la categoría de una tarea."""

    UNIVERSIDAD = "Universidad"
    TRABAJO = "Trabajo"
    PERSONAL = "Personal"


class Task(Base):
    """Representa una tarea almacenada en la base de datos."""

    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[Priority] = mapped_column(
        SAEnum(
            Priority,
            name="task_priority",
            native_enum=False,
            create_constraint=True,
            validate_strings=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
        default=Priority.MEDIA,
    )
    category: Mapped[Category] = mapped_column(
        SAEnum(
            Category,
            name="task_category",
            native_enum=False,
            create_constraint=True,
            validate_strings=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
        default=Category.PERSONAL,
    )
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.now,
        server_default=func.current_timestamp(),
    )