"""Grade schedule domain entity."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Self

from domain.base_entity import resolve_actor_code, resolve_timestamp
from domain.study_year.errors import GradeSchedulePeriodError
from domain.study_year.study_year_base_entity import StudyYearBaseEntity


@dataclass(frozen=True, slots=True, kw_only=True)
class GradeSchedule(StudyYearBaseEntity):
    """Dated activity on a specific grade's schedule."""

    grade_id: uuid.UUID
    general_schedule_id: uuid.UUID | None
    schedule_activity_type_id: uuid.UUID
    name: str
    start_at: datetime
    end_at: datetime | None
    detail: str | None
    is_attendance_check: bool
    source_snapshot_at: datetime | None

    def __post_init__(self) -> None:
        """Reject schedules that end before they start."""
        if self.end_at is not None and self.end_at < self.start_at:
            raise GradeSchedulePeriodError(
                start_at=self.start_at,
                end_at=self.end_at,
            )

    def update_details(
        self,
        *,
        grade_id: uuid.UUID,
        general_schedule_id: uuid.UUID | None,
        schedule_activity_type_id: uuid.UUID,
        name: str,
        start_at: datetime,
        end_at: datetime | None,
        detail: str | None,
        is_attendance_check: bool,
        source_snapshot_at: datetime | None,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this schedule with updated details and audit metadata."""
        return replace(
            self,
            grade_id=grade_id,
            general_schedule_id=general_schedule_id,
            schedule_activity_type_id=schedule_activity_type_id,
            name=name,
            start_at=start_at,
            end_at=end_at,
            detail=detail,
            is_attendance_check=is_attendance_check,
            source_snapshot_at=source_snapshot_at,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )
