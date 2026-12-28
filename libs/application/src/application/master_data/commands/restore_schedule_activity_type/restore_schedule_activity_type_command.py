"""Command restoring a soft-deleted schedule activity type."""

from cqrs import Request, Response

from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)


class RestoreScheduleActivityTypeResult(Response):
    """Schedule activity type restored by the command."""

    item: ScheduleActivityTypeView


class RestoreScheduleActivityTypeCommand(
    Request[RestoreScheduleActivityTypeResult],
):
    """Ask to restore a soft-deleted schedule activity type."""

    activity_type_code: str
