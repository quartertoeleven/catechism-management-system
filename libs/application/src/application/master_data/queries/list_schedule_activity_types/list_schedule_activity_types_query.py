"""Query listing schedule activity types."""

from cqrs import Request, Response

from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)


class ListScheduleActivityTypesResult(Response):
    """Schedule activity types returned by the list query."""

    items: list[ScheduleActivityTypeView]


class ListScheduleActivityTypesQuery(Request[ListScheduleActivityTypesResult]):
    """Ask for every schedule activity type."""

    include_inactive: bool = True
