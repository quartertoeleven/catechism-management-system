"""General schedule domain entity."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Self

from domain.base_entity import resolve_actor_code, resolve_timestamp
from domain.study_year.errors import GeneralSchedulePeriodError
from domain.study_year.study_year_base_entity import StudyYearBaseEntity


@dataclass(frozen=True, slots=True, kw_only=True)
class GeneralSchedule(StudyYearBaseEntity):
    """Dated activity on a study year's general schedule."""

    schedule_activity_type_id: uuid.UUID
    name: str
    start_at: datetime
    end_at: datetime | None
    detail: str | None
    is_attendance_check: bool

    def __post_init__(self) -> None:
        """Reject schedules that end before they start."""
        if self.end_at is not None and self.end_at < self.start_at:
            raise GeneralSchedulePeriodError(
                start_at=self.start_at,
                end_at=self.end_at,
            )

    def update_details(
        self,
        *,
        schedule_activity_type_id: uuid.UUID,
        name: str,
        start_at: datetime,
        end_at: datetime | None,
        detail: str | None,
        is_attendance_check: bool,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this schedule with updated details and audit metadata."""
        return replace(
            self,
            schedule_activity_type_id=schedule_activity_type_id,
            name=name,
            start_at=start_at,
            end_at=end_at,
            detail=detail,
            is_attendance_check=is_attendance_check,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )
