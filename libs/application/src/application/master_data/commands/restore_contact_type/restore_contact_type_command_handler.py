"""Handler for the restore contact type command."""

from cqrs import RequestHandler
from domain.master_data import (
    ContactTypeNotFoundError,
    ContactTypeRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.restore_contact_type.restore_contact_type_command import (
    RestoreContactTypeCommand,
    RestoreContactTypeResult,
)
from application.master_data.contact_type_views import ContactTypeView


class RestoreContactTypeCommandHandler(
    RequestHandler[RestoreContactTypeCommand, RestoreContactTypeResult],
):
    """Restore a soft-deleted contact type and commit it."""

    def __init__(
        self,
        contact_types: ContactTypeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._contact_types = contact_types
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: RestoreContactTypeCommand,
    ) -> RestoreContactTypeResult:
        """Restore a deleted contact type without changing its other fields."""
        async with self._unit_of_work:
            existing = await self._contact_types.get_by_code_including_deleted(
                request.contact_type_code
            )
            if existing is None or not existing.is_deleted:
                raise ContactTypeNotFoundError(request.contact_type_code)

            restored = existing.restore(actor_code=self._actor.code)
            await self._contact_types.restore(restored)
            await self._unit_of_work.commit()

            return RestoreContactTypeResult(
                item=ContactTypeView.from_entity(restored),
            )
