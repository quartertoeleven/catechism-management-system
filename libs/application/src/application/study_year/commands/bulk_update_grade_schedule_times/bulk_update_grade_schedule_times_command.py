"""Command for bulk updating grade schedule times."""

import uuid
from datetime import time

from cqrs import Request, Response


class BulkUpdateGradeScheduleTimesResult(Response):
    """Count of grade schedules updated by the bulk operation."""

    updated: int


class BulkUpdateGradeScheduleTimesCommand(
    Request[BulkUpdateGradeScheduleTimesResult],
):
    """Ask to update start and end times for grade schedules of a type."""

    study_year_code: str
    grade_id: uuid.UUID
    schedule_activity_type_id: uuid.UUID
    start_time: time
    keep_end_at: bool = False
    end_time: time | None = None
