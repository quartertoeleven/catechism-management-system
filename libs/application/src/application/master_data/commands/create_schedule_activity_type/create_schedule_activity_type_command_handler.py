"""Handler for the create schedule activity type command."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import (
    ScheduleActivityTypeCodeAlreadyExistsError,
    ScheduleActivityTypeRepository,
)

from application.common.audit import CurrentActor, resolve_actor_code
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.create_schedule_activity_type.create_schedule_activity_type_command import (
    CreateScheduleActivityTypeCommand,
    CreateScheduleActivityTypeResult,
)
from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)


class CreateScheduleActivityTypeHandler(
    RequestHandler[
        CreateScheduleActivityTypeCommand,
        CreateScheduleActivityTypeResult,
    ],
):
    """Create a schedule activity type and commit it."""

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
        request: CreateScheduleActivityTypeCommand,
    ) -> CreateScheduleActivityTypeResult:
        """Insert a new activity type unless its code is taken."""
        actor_code = await resolve_actor_code(self._actor, self._catechists)

        existing = await self._activity_types.get_by_code(request.code)
        if existing is not None:
            raise ScheduleActivityTypeCodeAlreadyExistsError(request.code)

        created = await self._activity_types.create(
            code=request.code,
            name=request.name,
            color=request.color,
            actor_code=actor_code,
        )
        await self._unit_of_work.commit()

        return CreateScheduleActivityTypeResult(
            item=ScheduleActivityTypeView.from_entity(created),
        )
