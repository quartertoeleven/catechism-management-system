"""Command creating a general schedule."""

import uuid
from datetime import datetime

from cqrs import Request, Response

from application.study_year.general_schedule_views import GeneralScheduleView


class CreateGeneralScheduleResult(Response):
    """General schedule created by the command."""

    item: GeneralScheduleView


class CreateGeneralScheduleCommand(
    Request[CreateGeneralScheduleResult],
):
    """Ask to create a new general schedule in a study year."""

    study_year_code: str
    schedule_activity_type_id: uuid.UUID
    name: str
    start_at: datetime
    end_at: datetime | None = None
    detail: str | None = None
    is_attendance_check: bool = True
