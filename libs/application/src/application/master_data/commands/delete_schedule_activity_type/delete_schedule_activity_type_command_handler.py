"""Handler for the delete schedule activity type command."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import (
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeRepository,
    ScheduleActivityTypeSystemError,
)

from application.common.audit import CurrentActor, resolve_actor_code
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.delete_schedule_activity_type.delete_schedule_activity_type_command import (
    DeleteScheduleActivityTypeCommand,
)


class DeleteScheduleActivityTypeHandler(
    RequestHandler[DeleteScheduleActivityTypeCommand, None],
):
    """Soft-delete a schedule activity type and commit it."""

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

    async def handle(self, request: DeleteScheduleActivityTypeCommand) -> None:
        """Delete an existing activity type unless it is a system type."""
        row = await self._activity_types.get(request.activity_type_id)
        if row is None:
            raise ScheduleActivityTypeNotFoundError(request.activity_type_id)
        if row.is_system:
            raise ScheduleActivityTypeSystemError(request.activity_type_id)

        actor_code = await resolve_actor_code(self._actor, self._catechists)
        await self._activity_types.delete(
            request.activity_type_id,
            actor_code=actor_code,
        )
        await self._unit_of_work.commit()
