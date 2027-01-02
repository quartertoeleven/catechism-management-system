"""ORM model for parent guardian relations."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from sqlalchemy import Boolean, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.persistence.base import BaseEntity
from infrastructure.persistence.constants import (
    CODE_MAX_LENGTH,
    MASTER_DATA_SCHEMA,
    NAME_MAX_LENGTH,
)

if TYPE_CHECKING:
    from infrastructure.persistence.directory.student_parent_guardian import (
        StudentParentGuardian,
    )


class ParentGuardianRelation(BaseEntity):
    """Relationship of a parent or guardian to a student."""

    __tablename__ = "parent_guardian_relations"
    __table_args__: ClassVar[dict[str, str]] = {"schema": MASTER_DATA_SCHEMA}

    code: Mapped[str] = mapped_column(
        String(CODE_MAX_LENGTH), nullable=False, unique=True
    )
    name: Mapped[str] = mapped_column(String(NAME_MAX_LENGTH), nullable=False)
    is_system: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )

    student_links: Mapped[list[StudentParentGuardian]] = relationship(
        back_populates="relation"
    )
