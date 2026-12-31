"""Handler for the update contact type command."""

from cqrs import RequestHandler
from domain.master_data import (
    ContactTypeNotFoundError,
    ContactTypeRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.update_contact_type.update_contact_type_command import (
    UpdateContactTypeCommand,
    UpdateContactTypeResult,
)
from application.master_data.contact_type_views import ContactTypeView


class UpdateContactTypeCommandHandler(
    RequestHandler[UpdateContactTypeCommand, UpdateContactTypeResult],
):
    """Update a contact type and commit it."""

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
        request: UpdateContactTypeCommand,
    ) -> UpdateContactTypeResult:
        """Update an existing contact type or report it as missing."""
        async with self._unit_of_work:
            existing = await self._contact_types.get_by_code(request.contact_type_code)
            if existing is None:
                raise ContactTypeNotFoundError(request.contact_type_code)

            updated = existing.update_details(
                name=request.name,
                icon_name=request.icon_name,
                actor_code=self._actor.code,
            )
            await self._contact_types.update(updated)
            await self._unit_of_work.commit()

            return UpdateContactTypeResult(
                item=ContactTypeView.from_entity(updated),
            )
