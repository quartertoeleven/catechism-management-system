"""Handler for the update parent guardian profile command."""

from __future__ import annotations

from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.directory.errors import (
    ParentGuardianContactNotFoundError,
    ParentGuardianNotFoundError,
)
from domain.directory.repositories import ParentGuardianRepository
from domain.master_data import ContactTypeRepository

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.directory.commands.update_parent_guardian_profile.update_parent_guardian_profile_command import (
    UpdateParentGuardianProfileCommand,
    UpdateParentGuardianProfileResult,
)
from application.directory.contact_entries import (
    build_contacts,
    load_active_contact_types,
)
from application.directory.student_views import ParentGuardianView


class UpdateParentGuardianProfileCommandHandler(
    RequestHandler[
        UpdateParentGuardianProfileCommand,
        UpdateParentGuardianProfileResult,
    ],
):
    """Update shared guardian fields and reconcile guardian-owned contacts."""

    def __init__(
        self,
        parent_guardians: ParentGuardianRepository,
        contact_types: ContactTypeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._parent_guardians = parent_guardians
        self._contact_types = contact_types
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: UpdateParentGuardianProfileCommand,
    ) -> UpdateParentGuardianProfileResult:
        """Validate contacts and persist shared guardian changes."""
        async with self._unit_of_work:
            existing = await self._parent_guardians.get(request.parent_guardian_id)
            if existing is None:
                raise ParentGuardianNotFoundError(request.parent_guardian_id)

            contact_types = await load_active_contact_types(
                self._contact_types,
                request.profile.contacts,
            )
            existing_contacts = {contact.id: contact for contact in existing.contacts}
            at = datetime.now(UTC)
            contacts = build_contacts(
                entries=request.profile.contacts,
                existing_contacts=existing_contacts,
                contact_types=contact_types,
                owner_field="parent_guardian_id",
                owner_id=existing.id,
                actor_code=self._actor.code,
                at=at,
                missing_contact_error=ParentGuardianContactNotFoundError,
            )
            updated = existing.update_profile(
                full_name=request.profile.full_name,
                saint_name=request.profile.saint_name,
                job=request.profile.job,
                note=request.profile.note,
                contacts=contacts,
                actor_code=self._actor.code,
                at=at,
            )
            await self._parent_guardians.update(updated)
            await self._unit_of_work.commit()

            reloaded = await self._parent_guardians.get(request.parent_guardian_id)
            if reloaded is None:
                raise ParentGuardianNotFoundError(request.parent_guardian_id)
            return UpdateParentGuardianProfileResult(
                item=ParentGuardianView.from_entity(reloaded),
            )
