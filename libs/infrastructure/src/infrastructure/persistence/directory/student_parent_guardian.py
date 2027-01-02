"""ORM model for student parent/guardian links."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, ClassVar

from sqlalchemy import ForeignKey, Index, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.persistence.base import BaseEntity
from infrastructure.persistence.constants import DIRECTORY_SCHEMA, MASTER_DATA_SCHEMA

if TYPE_CHECKING:
    from infrastructure.persistence.directory.parent_guardian import ParentGuardian
    from infrastructure.persistence.directory.student import Student
    from infrastructure.persistence.master_data.parent_guardian_relation import (
        ParentGuardianRelation,
    )


class StudentParentGuardian(BaseEntity):
    """Link between a student and a shared parent/guardian record."""

    __tablename__ = "student_parents_guardians"
    __table_args__: ClassVar[tuple[Index, dict[str, str]]] = (
        Index(
            "uq_student_parents_guardians_active_pair",
            "student_id",
            "parent_guardian_id",
            unique=True,
            postgresql_where=text("NOT is_deleted"),
        ),
        {"schema": DIRECTORY_SCHEMA},
    )

    student_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{DIRECTORY_SCHEMA}.students.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )
    parent_guardian_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{DIRECTORY_SCHEMA}.parents_guardians.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )
    relation_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{MASTER_DATA_SCHEMA}.parent_guardian_relations.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    student: Mapped[Student] = relationship(back_populates="parent_guardians")
    parent_guardian: Mapped[ParentGuardian] = relationship(
        back_populates="student_links"
    )
    relation: Mapped[ParentGuardianRelation] = relationship(
        back_populates="student_links"
    )
