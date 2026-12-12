"""Command creating a schedule activity type."""

from cqrs import Request, Response

from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)


class CreateScheduleActivityTypeResult(Response):
    """Schedule activity type created by the command."""

    item: ScheduleActivityTypeView


class CreateScheduleActivityTypeCommand(
    Request[CreateScheduleActivityTypeResult],
):
    """Ask to create a new schedule activity type."""

    code: str
    name: str
    color: str | None = None
