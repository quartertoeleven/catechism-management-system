"""Handler for the get schedule activity type query."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import (
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeRepository,
)

from application.common.audit import resolve_actor_names
from application.master_data.queries.get_schedule_activity_type.get_schedule_activity_type_query import (
    GetScheduleActivityTypeQuery,
    GetScheduleActivityTypeResult,
)
from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeDetailView,
)


class GetScheduleActivityTypeQueryHandler(
    RequestHandler[GetScheduleActivityTypeQuery, GetScheduleActivityTypeResult]
):
    """Read a single schedule activity type with audit metadata."""

    def __init__(
        self,
        activity_types: ScheduleActivityTypeRepository,
        catechists: CatechistRepository,
    ) -> None:
        self._activity_types = activity_types
        self._catechists = catechists

    async def handle(
        self,
        request: GetScheduleActivityTypeQuery,
    ) -> GetScheduleActivityTypeResult:
        """Return the activity type or report it as missing."""
        row = await self._activity_types.get_by_code(request.activity_type_code)
        if row is None:
            raise ScheduleActivityTypeNotFoundError(request.activity_type_code)

        names = await resolve_actor_names(
            self._catechists,
            (row.created_by, row.updated_by),
        )

        return GetScheduleActivityTypeResult(
            item=ScheduleActivityTypeDetailView.from_entity(
                row,
                created_by_name=_name_for(names, row.created_by),
                updated_by_name=_name_for(names, row.updated_by),
            ),
        )


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
