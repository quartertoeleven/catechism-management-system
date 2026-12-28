"""Handler for the restore schedule activity type command."""

from cqrs import RequestHandler
from domain.master_data import (
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.restore_schedule_activity_type.restore_schedule_activity_type_command import (
    RestoreScheduleActivityTypeCommand,
    RestoreScheduleActivityTypeResult,
)
from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)


class RestoreScheduleActivityTypeCommandHandler(
    RequestHandler[
        RestoreScheduleActivityTypeCommand,
        RestoreScheduleActivityTypeResult,
    ],
):
    """Restore a soft-deleted schedule activity type and commit it."""

    def __init__(
        self,
        activity_types: ScheduleActivityTypeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._activity_types = activity_types
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: RestoreScheduleActivityTypeCommand,
    ) -> RestoreScheduleActivityTypeResult:
        """Restore a deleted activity type without changing its other fields."""
        async with self._unit_of_work:
            existing = await self._activity_types.get_by_code_including_deleted(
                request.activity_type_code
            )
            if existing is None or not existing.is_deleted:
                raise ScheduleActivityTypeNotFoundError(request.activity_type_code)

            restored = existing.restore(actor_code=self._actor.code)
            await self._activity_types.restore(restored)
            await self._unit_of_work.commit()

            return RestoreScheduleActivityTypeResult(
                item=ScheduleActivityTypeView.from_entity(restored),
            )
