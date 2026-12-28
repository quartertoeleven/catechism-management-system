"""Command updating a general schedule."""

import uuid
from datetime import datetime

from cqrs import Request, Response

from application.study_year.general_schedule_views import GeneralScheduleView


class UpdateGeneralScheduleResult(Response):
    """General schedule updated by the command."""

    item: GeneralScheduleView


class UpdateGeneralScheduleCommand(
    Request[UpdateGeneralScheduleResult],
):
    """Ask to update an existing general schedule in a study year."""

    study_year_code: str
    schedule_id: uuid.UUID
    schedule_activity_type_id: uuid.UUID
    name: str
    start_at: datetime
    end_at: datetime | None = None
    detail: str | None = None
    is_attendance_check: bool = True
