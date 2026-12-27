"""Command creating a grade schedule."""

import uuid
from datetime import datetime

from cqrs import Request, Response

from application.study_year.grade_schedule_views import GradeScheduleView


class CreateGradeScheduleResult(Response):
    """Grade schedule created by the command."""

    item: GradeScheduleView


class CreateGradeScheduleCommand(
    Request[CreateGradeScheduleResult],
):
    """Ask to create a new grade schedule for a grade in a study year."""

    study_year_code: str
    grade_id: uuid.UUID
    schedule_activity_type_id: uuid.UUID
    name: str
    start_at: datetime
    end_at: datetime | None = None
    detail: str | None = None
    is_attendance_check: bool = True
    general_schedule_id: uuid.UUID | None = None
