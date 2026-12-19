"""Transport-neutral view for grade schedules."""

import uuid
from dataclasses import dataclass
from datetime import datetime

from domain.master_data.schedule_activity_type import ScheduleActivityType
from domain.study_year.grade_schedule import GradeSchedule


@dataclass(frozen=True, slots=True)
class GradeScheduleView:
    """Grade schedule exposed to the API layer."""

    id: uuid.UUID
    grade_id: uuid.UUID
    general_schedule_id: uuid.UUID | None
    schedule_activity_type_id: uuid.UUID
    schedule_activity_type_code: str
    schedule_activity_type_name: str
    schedule_activity_type_color: str | None
    name: str
    start_at: datetime
    end_at: datetime | None
    detail: str | None
    is_attendance_check: bool
    source_snapshot_at: datetime | None
    created_at: datetime
    updated_at: datetime
    created_by: str | None
    updated_by: str | None
    created_by_name: str | None = None
    updated_by_name: str | None = None

    @classmethod
    def from_entity(
        cls,
        entity: GradeSchedule,
        activity_type: ScheduleActivityType,
        *,
        created_by_name: str | None = None,
        updated_by_name: str | None = None,
    ) -> GradeScheduleView:
        """Build a view from a schedule and its activity type."""
        return cls(
            id=entity.id,
            grade_id=entity.grade_id,
            general_schedule_id=entity.general_schedule_id,
            schedule_activity_type_id=entity.schedule_activity_type_id,
            schedule_activity_type_code=activity_type.code,
            schedule_activity_type_name=activity_type.name,
            schedule_activity_type_color=activity_type.color,
            name=entity.name,
            start_at=entity.start_at,
            end_at=entity.end_at,
            detail=entity.detail,
            is_attendance_check=entity.is_attendance_check,
            source_snapshot_at=entity.source_snapshot_at,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_by_name=created_by_name,
            updated_by_name=updated_by_name,
        )
