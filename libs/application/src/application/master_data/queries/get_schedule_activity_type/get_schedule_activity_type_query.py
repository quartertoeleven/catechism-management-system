"""Query fetching a schedule activity type."""

import uuid

from cqrs import Request, Response

from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeDetailView,
)


class GetScheduleActivityTypeResult(Response):
    """Schedule activity type detail returned by the query."""

    item: ScheduleActivityTypeDetailView


class GetScheduleActivityTypeQuery(
    Request[GetScheduleActivityTypeResult],
):
    """Ask for a single schedule activity type."""

    activity_type_id: uuid.UUID
