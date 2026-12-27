"""Command syncing grade schedules from general schedules."""

import uuid
from datetime import date

from cqrs import Request, Response


class SyncGradeSchedulesResult(Response):
    """Counts of grade schedules created and updated by the sync."""

    created: int
    updated: int


class SyncGradeSchedulesCommand(
    Request[SyncGradeSchedulesResult],
):
    """Ask to sync grade schedules from general schedules for a study year."""

    study_year_code: str
    grade_id: uuid.UUID
    schedule_activity_type_ids: list[uuid.UUID]
    date_from: date | None = None
    date_to: date | None = None
    sync_name: bool = True
    sync_start_time: bool = True
    sync_end_time: bool = True
    sync_detail: bool = True
    create_end_time: bool = True
    create_detail: bool = True
