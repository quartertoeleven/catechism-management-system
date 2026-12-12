"""ORM model for study years."""

from __future__ import annotations

from typing import ClassVar

from sqlalchemy import Boolean, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.persistence.base import BaseEntity
from infrastructure.persistence.constants import (
    CODE_MAX_LENGTH,
    MASTER_DATA_SCHEMA,
    NAME_MAX_LENGTH,
)


class StudyYear(BaseEntity):
    """Academic or catechetical study year."""

    __tablename__ = "study_years"
    __table_args__: ClassVar[tuple[Index, dict[str, str]]] = (
        Index(
            "uq_study_years_single_current",
            "is_current",
            unique=True,
            postgresql_where=text("is_current AND NOT is_deleted"),
        ),
        {"schema": MASTER_DATA_SCHEMA},
    )

    code: Mapped[str] = mapped_column(
        String(CODE_MAX_LENGTH), nullable=False, unique=True
    )
    name: Mapped[str] = mapped_column(String(NAME_MAX_LENGTH), nullable=False)
    is_current: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    is_readonly: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
