"""Handler for the create contact type command."""

import uuid
from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.master_data import (
    ContactType,
    ContactTypeCodeAlreadyExistsError,
    ContactTypeCodeExistsAsSoftDeletedError,
    ContactTypeRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.create_contact_type.create_contact_type_command import (
    CreateContactTypeCommand,
    CreateContactTypeResult,
)
from application.master_data.contact_type_views import ContactTypeView


class CreateContactTypeCommandHandler(
    RequestHandler[CreateContactTypeCommand, CreateContactTypeResult],
):
    """Create a contact type and commit it."""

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
        request: CreateContactTypeCommand,
    ) -> CreateContactTypeResult:
        """Insert a new contact type unless its code is taken."""
        at = datetime.now(UTC)
        contact_type = ContactType(
            id=uuid.uuid7(),
            is_active=True,
            is_deleted=False,
            created_at=at,
            updated_at=at,
            created_by=self._actor.code,
            updated_by=self._actor.code,
            code=request.code,
            name=request.name,
            icon_name=request.icon_name,
            is_system=False,
        )

        async with self._unit_of_work:
            existing = await self._contact_types.get_by_code_including_deleted(
                request.code
            )
            if existing is not None:
                if existing.is_deleted:
                    raise ContactTypeCodeExistsAsSoftDeletedError(
                        code=request.code,
                        contact_type_name=existing.name,
                    )
                raise ContactTypeCodeAlreadyExistsError(request.code)

            await self._contact_types.add(contact_type)
            await self._unit_of_work.commit()

            return CreateContactTypeResult(
                item=ContactTypeView.from_entity(contact_type),
            )
