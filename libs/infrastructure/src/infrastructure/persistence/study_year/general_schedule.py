"""ORM model for general schedules."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import ClassVar

from domain.study_year.constants import GENERAL_SCHEDULE_NAME_MAX_LENGTH
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.persistence.constants import (
    MASTER_DATA_SCHEMA,
    STUDY_YEAR_SCHEMA,
)
from infrastructure.persistence.study_year.study_year_base_entity import (
    StudyYearBaseEntity,
)


class GeneralSchedule(StudyYearBaseEntity):
    """Dated activity on a study year's general schedule."""

    __tablename__ = "general_schedules"
    __table_args__: ClassVar[tuple[CheckConstraint, dict[str, str]]] = (
        CheckConstraint(
            "end_at IS NULL OR end_at >= start_at",
            name="period",
        ),
        {"schema": STUDY_YEAR_SCHEMA},
    )

    schedule_activity_type_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{MASTER_DATA_SCHEMA}.schedule_activity_types.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(
        String(GENERAL_SCHEDULE_NAME_MAX_LENGTH),
        nullable=False,
    )
    start_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    end_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    detail: Mapped[str | None] = mapped_column(Text)
    is_attendance_check: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true"),
    )
