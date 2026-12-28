"""ORM models for units and unit catechist assignments."""

from __future__ import annotations

import uuid
from typing import ClassVar

from domain.study_year.constants import (
    UNIT_CODE_MAX_LENGTH,
    UNIT_NAME_MAX_LENGTH,
)
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.persistence.base import Base
from infrastructure.persistence.constants import (
    DIRECTORY_SCHEMA,
    STUDY_YEAR_SCHEMA,
)
from infrastructure.persistence.study_year.study_year_base_entity import (
    StudyYearBaseEntity,
)


class Unit(StudyYearBaseEntity):
    """Class unit within a grade."""

    __tablename__ = "units"
    __table_args__: ClassVar[dict[str, str]] = {"schema": STUDY_YEAR_SCHEMA}

    grade_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{STUDY_YEAR_SCHEMA}.grades.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )
    code: Mapped[str] = mapped_column(
        String(UNIT_CODE_MAX_LENGTH),
        nullable=False,
        unique=True,
        index=True,
    )
    name: Mapped[str] = mapped_column(
        String(UNIT_NAME_MAX_LENGTH),
        nullable=False,
    )


class UnitCatechist(Base):
    """Plain join row assigning a catechist to a unit."""

    __tablename__ = "unit_catechists"
    __table_args__: ClassVar[dict[str, str]] = {"schema": STUDY_YEAR_SCHEMA}

    unit_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{STUDY_YEAR_SCHEMA}.units.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )
    catechist_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{DIRECTORY_SCHEMA}.catechists.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )
