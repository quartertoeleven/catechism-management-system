"""ORM model for grades."""

from __future__ import annotations

import uuid
from typing import ClassVar

from domain.study_year.constants import (
    GRADE_CODE_MAX_LENGTH,
    GRADE_NAME_MAX_LENGTH,
)
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.persistence.constants import (
    DIRECTORY_SCHEMA,
    STUDY_YEAR_SCHEMA,
)
from infrastructure.persistence.study_year.study_year_base_entity import (
    StudyYearBaseEntity,
)


class Grade(StudyYearBaseEntity):
    """Class group within a study year with its catechist leadership."""

    __tablename__ = "grades"
    __table_args__: ClassVar[dict[str, str]] = {"schema": STUDY_YEAR_SCHEMA}

    code: Mapped[str] = mapped_column(
        String(GRADE_CODE_MAX_LENGTH),
        nullable=False,
        unique=True,
        index=True,
    )
    name: Mapped[str] = mapped_column(
        String(GRADE_NAME_MAX_LENGTH),
        nullable=False,
    )
    leader_catechist_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{DIRECTORY_SCHEMA}.catechists.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )
    vice_leader_catechist_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{DIRECTORY_SCHEMA}.catechists.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )
    secretary_catechist_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey(
            f"{DIRECTORY_SCHEMA}.catechists.id",
            ondelete="RESTRICT",
        ),
        nullable=True,
    )
    treasurer_catechist_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey(
            f"{DIRECTORY_SCHEMA}.catechists.id",
            ondelete="RESTRICT",
        ),
        nullable=True,
    )
