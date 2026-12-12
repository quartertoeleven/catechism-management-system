"""ORM model for schedule activity types."""

from __future__ import annotations

from typing import ClassVar

from sqlalchemy import Boolean, String, text
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.persistence.base import Base
from infrastructure.persistence.constants import (
    CODE_MAX_LENGTH,
    COLOR_MAX_LENGTH,
    MASTER_DATA_SCHEMA,
    NAME_MAX_LENGTH,
)
from infrastructure.persistence.mixins import (
    AuditMixin,
    IsActiveMixin,
    SoftDeleteMixin,
    Uuid7PrimaryKeyMixin,
)


class ScheduleActivityType(
    Uuid7PrimaryKeyMixin,
    IsActiveMixin,
    SoftDeleteMixin,
    AuditMixin,
    Base,
):
    """Type of activity that can appear on a schedule."""

    __tablename__ = "schedule_activity_types"
    __table_args__: ClassVar[dict[str, str]] = {"schema": MASTER_DATA_SCHEMA}

    code: Mapped[str] = mapped_column(
        String(CODE_MAX_LENGTH), nullable=False, unique=True
    )
    name: Mapped[str] = mapped_column(String(NAME_MAX_LENGTH), nullable=False)
    color: Mapped[str | None] = mapped_column(String(COLOR_MAX_LENGTH))
    is_system: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
