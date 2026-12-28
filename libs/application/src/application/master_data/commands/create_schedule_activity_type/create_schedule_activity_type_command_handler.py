"""Handler for the create schedule activity type command."""

import uuid
from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.master_data import (
    ScheduleActivityType,
    ScheduleActivityTypeCodeAlreadyExistsError,
    ScheduleActivityTypeCodeExistsAsSoftDeletedError,
    ScheduleActivityTypeRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.create_schedule_activity_type.create_schedule_activity_type_command import (
    CreateScheduleActivityTypeCommand,
    CreateScheduleActivityTypeResult,
)
from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)


class CreateScheduleActivityTypeCommandHandler(
    RequestHandler[
        CreateScheduleActivityTypeCommand,
        CreateScheduleActivityTypeResult,
    ],
):
    """Create a schedule activity type and commit it."""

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
        request: CreateScheduleActivityTypeCommand,
    ) -> CreateScheduleActivityTypeResult:
        """Insert a new activity type unless its code is taken."""
        at = datetime.now(UTC)
        activity_type = ScheduleActivityType(
            id=uuid.uuid7(),
            is_active=True,
            is_deleted=False,
            created_at=at,
            updated_at=at,
            created_by=self._actor.code,
            updated_by=self._actor.code,
            code=request.code,
            name=request.name,
            color=request.color,
            is_system=False,
        )

        async with self._unit_of_work:
            existing = await self._activity_types.get_by_code_including_deleted(
                request.code
            )
            if existing is not None:
                if existing.is_deleted:
                    raise ScheduleActivityTypeCodeExistsAsSoftDeletedError(
                        code=request.code,
                        activity_type_name=existing.name,
                    )
                raise ScheduleActivityTypeCodeAlreadyExistsError(request.code)

            await self._activity_types.add(activity_type)
            await self._unit_of_work.commit()

            return CreateScheduleActivityTypeResult(
                item=ScheduleActivityTypeView.from_entity(activity_type),
            )
