"""Handler for the delete contact type command."""

from cqrs import RequestHandler
from domain.master_data import (
    ContactTypeNotFoundError,
    ContactTypeRepository,
    ContactTypeSystemError,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.delete_contact_type.delete_contact_type_command import (
    DeleteContactTypeCommand,
)


class DeleteContactTypeCommandHandler(
    RequestHandler[DeleteContactTypeCommand, None],
):
    """Soft-delete a contact type and commit it."""

    def __init__(
        self,
        contact_types: ContactTypeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._contact_types = contact_types
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(self, request: DeleteContactTypeCommand) -> None:
        """Delete an existing contact type unless it is a system type."""
        async with self._unit_of_work:
            existing = await self._contact_types.get_by_code(request.contact_type_code)
            if existing is None:
                raise ContactTypeNotFoundError(request.contact_type_code)
            if existing.is_system:
                raise ContactTypeSystemError(request.contact_type_code)

            deleted = existing.delete(actor_code=self._actor.code)
            await self._contact_types.delete(deleted)
            await self._unit_of_work.commit()
