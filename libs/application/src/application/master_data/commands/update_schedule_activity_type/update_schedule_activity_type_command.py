"""Command updating a schedule activity type."""

import uuid

from cqrs import Request, Response

from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)


class UpdateScheduleActivityTypeResult(Response):
    """Schedule activity type updated by the command."""

    item: ScheduleActivityTypeView


class UpdateScheduleActivityTypeCommand(
    Request[UpdateScheduleActivityTypeResult],
):
    """Ask to update an existing schedule activity type."""

    activity_type_id: uuid.UUID
    name: str
    color: str | None = None
