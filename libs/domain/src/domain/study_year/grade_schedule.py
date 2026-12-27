"""Grade schedule domain entity."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Self

from domain.base_entity import resolve_actor_code, resolve_timestamp
from domain.study_year.errors import GradeSchedulePeriodError
from domain.study_year.general_schedule import GeneralSchedule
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

    def update_time(
        self,
        *,
        start_at: datetime,
        end_at: datetime | None,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this schedule with updated start and end times."""
        return replace(
            self,
            start_at=start_at,
            end_at=end_at,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )

    def unlink_general_schedule(
        self,
        *,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this schedule detached from its general schedule source."""
        return replace(
            self,
            general_schedule_id=None,
            source_snapshot_at=None,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )

    def is_synced_from(self, source: GeneralSchedule) -> bool:
        """Return whether this schedule already reflects the source version."""
        return (
            self.source_snapshot_at is not None
            and self.source_snapshot_at >= source.updated_at
        )

    def apply_sync(
        self,
        source: GeneralSchedule,
        *,
        sync_name: bool,
        sync_start_time: bool,
        sync_end_time: bool,
        sync_detail: bool = True,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this schedule updated from a general schedule source."""
        start_at = self.start_at
        if sync_start_time:
            start_at = start_at.replace(
                hour=source.start_at.hour,
                minute=source.start_at.minute,
                second=source.start_at.second,
                microsecond=source.start_at.microsecond,
            )

        detail = self.detail
        if sync_detail and source.detail:
            if not detail:
                detail = source.detail
            elif source.detail not in detail:
                detail = f"{detail}\n\n{source.detail}"

        timestamp = resolve_timestamp(at)
        return replace(
            self,
            name=source.name if sync_name else self.name,
            start_at=start_at,
            end_at=source.end_at if sync_end_time else self.end_at,
            detail=detail,
            source_snapshot_at=timestamp,
            updated_at=timestamp,
            updated_by=resolve_actor_code(actor_code),
        )
