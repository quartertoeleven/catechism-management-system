"""ORM model for parent guardians."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.persistence.base import BaseEntity
from infrastructure.persistence.constants import (
    DIRECTORY_SCHEMA,
    JOB_MAX_LENGTH,
    NAME_MAX_LENGTH,
)

if TYPE_CHECKING:
    from infrastructure.persistence.directory.contact import Contact
    from infrastructure.persistence.directory.student_parent_guardian import (
        StudentParentGuardian,
    )


class ParentGuardian(BaseEntity):
    """Shared parent or guardian person record."""

    __tablename__ = "parents_guardians"
    __table_args__: ClassVar[dict[str, str]] = {"schema": DIRECTORY_SCHEMA}

    saint_name: Mapped[str | None] = mapped_column(String(NAME_MAX_LENGTH))
    full_name: Mapped[str] = mapped_column(String(NAME_MAX_LENGTH), nullable=False)
    job: Mapped[str | None] = mapped_column(String(JOB_MAX_LENGTH))
    note: Mapped[str | None] = mapped_column(Text)

    contacts: Mapped[list[Contact]] = relationship(back_populates="parent_guardian")
    student_links: Mapped[list[StudentParentGuardian]] = relationship(
        back_populates="parent_guardian"
    )
