"""Handler for the update student profile command."""

from __future__ import annotations

from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.directory.errors import (
    StudentContactNotFoundError,
    StudentNotFoundError,
)
from domain.directory.repositories import StudentRepository
from domain.master_data import ContactTypeRepository

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.directory.commands.update_student_profile.update_student_profile_command import (
    UpdateStudentProfileCommand,
    UpdateStudentProfileResult,
)
from application.directory.contact_entries import (
    ContactEntry,
    build_contacts,
    load_active_contact_types,
)
from application.directory.student_views import StudentProfileView


class UpdateStudentProfileCommandHandler(
    RequestHandler[UpdateStudentProfileCommand, UpdateStudentProfileResult],
):
    """Update a student profile and commit all sections atomically."""

    def __init__(
        self,
        students: StudentRepository,
        contact_types: ContactTypeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._students = students
        self._contact_types = contact_types
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: UpdateStudentProfileCommand,
    ) -> UpdateStudentProfileResult:
        """Validate references and persist profile sections inside one unit."""
        async with self._unit_of_work:
            existing = await self._students.get_by_code(request.student_code)
            if existing is None:
                raise StudentNotFoundError(request.student_code)

            entries = tuple(
                ContactEntry(
                    id=contact.id,
                    contact_type_id=contact.contact_type_id,
                    value=contact.value,
                    is_primary=contact.is_primary,
                    note=contact.note,
                )
                for contact in request.contact.contacts
            )
            contact_types = await load_active_contact_types(
                self._contact_types,
                entries,
            )
            existing_contacts = {contact.id: contact for contact in existing.contacts}
            at = datetime.now(UTC)
            contacts = build_contacts(
                entries=entries,
                existing_contacts=existing_contacts,
                contact_types=contact_types,
                owner_field="student_id",
                owner_id=existing.id,
                actor_code=self._actor.code,
                at=at,
                missing_contact_error=StudentContactNotFoundError,
            )
            updated = existing.update_profile(
                saint_name=request.personal.saint_name,
                first_name=request.personal.first_name,
                middle_name=request.personal.middle_name,
                last_name=request.personal.last_name,
                gender=request.personal.gender,
                date_of_birth=request.personal.date_of_birth,
                patron_saint_day=request.personal.patron_saint_day,
                patron_saint_month=request.personal.patron_saint_month,
                address1=request.contact.address1,
                address2=request.contact.address2,
                parish=request.parish.parish,
                parish_zone=request.parish.parish_zone,
                parish_sub_zone=request.parish.parish_sub_zone,
                contacts=contacts,
                parent_guardians=existing.parent_guardians,
                actor_code=self._actor.code,
                at=at,
            )
            await self._students.update(updated)
            await self._unit_of_work.commit()

            reloaded = await self._students.get_by_code(request.student_code)
            if reloaded is None:
                raise StudentNotFoundError(request.student_code)
            return UpdateStudentProfileResult(
                item=StudentProfileView.from_entity(reloaded),
            )
