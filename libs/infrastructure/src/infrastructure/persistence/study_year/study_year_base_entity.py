"""Shared ORM base for entities owned by a study year."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, declared_attr, mapped_column, relationship

from infrastructure.persistence.base import BaseEntity
from infrastructure.persistence.constants import MASTER_DATA_SCHEMA

if TYPE_CHECKING:
    from infrastructure.persistence.master_data.study_year import StudyYear


class StudyYearBaseEntity(BaseEntity):
    """Abstract model linked to the study year that owns it."""

    __abstract__ = True

    study_year_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{MASTER_DATA_SCHEMA}.study_years.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    @declared_attr
    def study_year(cls) -> Mapped[StudyYear]:
        """Return the study year that owns this record."""
        return relationship("StudyYear", lazy="raise")
