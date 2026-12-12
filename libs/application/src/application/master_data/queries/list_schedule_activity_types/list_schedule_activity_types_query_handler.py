"""Handler for the list schedule activity types query."""

from cqrs import RequestHandler
from domain.master_data import ScheduleActivityTypeRepository

from application.master_data.queries.list_schedule_activity_types.list_schedule_activity_types_query import (
    ListScheduleActivityTypesQuery,
    ListScheduleActivityTypesResult,
)
from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)


class ListScheduleActivityTypesQueryHandler(
    RequestHandler[ListScheduleActivityTypesQuery, ListScheduleActivityTypesResult]
):
    """Read schedule activity types from the repository."""

    def __init__(self, activity_types: ScheduleActivityTypeRepository) -> None:
        self._activity_types = activity_types

    async def handle(
        self,
        request: ListScheduleActivityTypesQuery,
    ) -> ListScheduleActivityTypesResult:
        """Return every requested schedule activity type."""
        rows = await self._activity_types.list(
            include_inactive=request.include_inactive
        )
        return ListScheduleActivityTypesResult(
            items=[ScheduleActivityTypeView.from_entity(row) for row in rows]
        )
