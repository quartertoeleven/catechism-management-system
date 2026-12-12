"""Handler for the update schedule activity type command."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import (
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeRepository,
)

from application.common.audit import CurrentActor, resolve_actor_code
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.update_schedule_activity_type.update_schedule_activity_type_command import (
    UpdateScheduleActivityTypeCommand,
    UpdateScheduleActivityTypeResult,
)
from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)


class UpdateScheduleActivityTypeHandler(
    RequestHandler[
        UpdateScheduleActivityTypeCommand,
        UpdateScheduleActivityTypeResult,
    ],
):
    """Update a schedule activity type and commit it."""

    def __init__(
        self,
        activity_types: ScheduleActivityTypeRepository,
        catechists: CatechistRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._activity_types = activity_types
        self._catechists = catechists
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: UpdateScheduleActivityTypeCommand,
    ) -> UpdateScheduleActivityTypeResult:
        """Update an existing activity type or report it as missing."""
        actor_code = await resolve_actor_code(self._actor, self._catechists)

        updated = await self._activity_types.update(
            request.activity_type_id,
            name=request.name,
            color=request.color,
            actor_code=actor_code,
        )
        if updated is None:
            raise ScheduleActivityTypeNotFoundError(request.activity_type_id)

        await self._unit_of_work.commit()

        return UpdateScheduleActivityTypeResult(
            item=ScheduleActivityTypeView.from_entity(updated),
        )
