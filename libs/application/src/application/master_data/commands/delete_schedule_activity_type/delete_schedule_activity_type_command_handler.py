"""Handler for the delete schedule activity type command."""

from cqrs import RequestHandler
from domain.master_data import (
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeRepository,
    ScheduleActivityTypeSystemError,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.delete_schedule_activity_type.delete_schedule_activity_type_command import (
    DeleteScheduleActivityTypeCommand,
)


class DeleteScheduleActivityTypeCommandHandler(
    RequestHandler[DeleteScheduleActivityTypeCommand, None],
):
    """Soft-delete a schedule activity type and commit it."""

    def __init__(
        self,
        activity_types: ScheduleActivityTypeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._activity_types = activity_types
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(self, request: DeleteScheduleActivityTypeCommand) -> None:
        """Delete an existing activity type unless it is a system type."""
        async with self._unit_of_work:
            existing = await self._activity_types.get_by_code(
                request.activity_type_code
            )
            if existing is None:
                raise ScheduleActivityTypeNotFoundError(request.activity_type_code)
            if existing.is_system:
                raise ScheduleActivityTypeSystemError(request.activity_type_code)

            deleted = existing.delete(actor_code=self._actor.code)
            await self._activity_types.delete(deleted)
            await self._unit_of_work.commit()
