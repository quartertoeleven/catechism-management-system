"""Handler for the add student parent guardian command."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Final

from cqrs import RequestHandler
from domain.directory.errors import (
    DuplicateParentGuardianLinkError,
    ParentGuardianNotFoundError,
    StudentNotFoundError,
)
from domain.directory.parent_guardian import ParentGuardian
from domain.directory.repositories import (
    ParentGuardianRepository,
    StudentRepository,
)
from domain.directory.student import Student
from domain.directory.validation import validate_contacts
from domain.master_data import (
    ContactTypeRepository,
    ParentGuardianRelationNotFoundError,
    ParentGuardianRelationRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.directory.commands.add_student_parent_guardian.add_student_parent_guardian_command import (
    AddStudentParentGuardianCommand,
    AddStudentParentGuardianResult,
)
from application.directory.contact_entries import (
    build_contacts,
    load_active_contact_types,
)
from application.directory.student_views import StudentProfileView

INVALID_GUARDIAN_CHOICE_MESSAGE: Final[str] = (
    "Provide exactly one of parent_guardian_id or new_parent_guardian."
)


class AddStudentParentGuardianCommandHandler(
    RequestHandler[
        AddStudentParentGuardianCommand,
        AddStudentParentGuardianResult,
    ],
):
    """Create or link a shared parent guardian for a student."""

    def __init__(
        self,
        students: StudentRepository,
        parent_guardians: ParentGuardianRepository,
        relations: ParentGuardianRelationRepository,
        contact_types: ContactTypeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._students = students
        self._parent_guardians = parent_guardians
        self._relations = relations
        self._contact_types = contact_types
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: AddStudentParentGuardianCommand,
    ) -> AddStudentParentGuardianResult:
        """Validate references and link a guardian inside one transaction."""
        if (request.parent_guardian_id is None) == (
            request.new_parent_guardian is None
        ):
            raise ValueError(INVALID_GUARDIAN_CHOICE_MESSAGE)

        async with self._unit_of_work:
            student = await self._students.get_by_code(request.student_code)
            if student is None:
                raise StudentNotFoundError(request.student_code)

            relation = await self._relations.get(request.relation_id)
            if relation is None or not relation.is_active:
                raise ParentGuardianRelationNotFoundError(request.relation_id)

            at = datetime.now(UTC)
            parent_guardian_id = await self._resolve_parent_guardian_id(
                student=student,
                request=request,
                at=at,
            )

            updated = student.add_parent_guardian(
                link_id=uuid.uuid7(),
                parent_guardian_id=parent_guardian_id,
                relation_id=relation.id,
                actor_code=self._actor.code,
                at=at,
            )
            await self._students.update(updated)
            await self._unit_of_work.commit()

            reloaded = await self._students.get_by_code(request.student_code)
            if reloaded is None:
                raise StudentNotFoundError(request.student_code)
            return AddStudentParentGuardianResult(
                item=StudentProfileView.from_entity(reloaded),
            )

    async def _resolve_parent_guardian_id(
        self,
        *,
        student: Student,
        request: AddStudentParentGuardianCommand,
        at: datetime,
    ) -> uuid.UUID:
        if request.parent_guardian_id is not None:
            for link in student.parent_guardians:
                if link.parent_guardian_id == request.parent_guardian_id:
                    raise DuplicateParentGuardianLinkError(request.parent_guardian_id)
            parent_guardian = await self._parent_guardians.get(
                request.parent_guardian_id
            )
            if parent_guardian is None or not parent_guardian.is_active:
                raise ParentGuardianNotFoundError(request.parent_guardian_id)
            return parent_guardian.id

        parent_guardian = await self._create_parent_guardian(
            request=request,
            at=at,
        )
        return parent_guardian.id

    async def _create_parent_guardian(
        self,
        *,
        request: AddStudentParentGuardianCommand,
        at: datetime,
    ) -> ParentGuardian:
        new_guardian = request.new_parent_guardian
        if new_guardian is None:
            raise ValueError(INVALID_GUARDIAN_CHOICE_MESSAGE)
        contact_types = await load_active_contact_types(
            self._contact_types,
            new_guardian.contacts,
        )
        parent_guardian_id = uuid.uuid7()
        contacts = build_contacts(
            entries=new_guardian.contacts,
            existing_contacts={},
            contact_types=contact_types,
            owner_field="parent_guardian_id",
            owner_id=parent_guardian_id,
            actor_code=self._actor.code,
            at=at,
            missing_contact_error=ValueError,
        )
        validate_contacts(contacts)
        parent_guardian = ParentGuardian(
            id=parent_guardian_id,
            is_active=True,
            is_deleted=False,
            created_at=at,
            updated_at=at,
            created_by=self._actor.code,
            updated_by=self._actor.code,
            full_name=new_guardian.full_name,
            saint_name=new_guardian.saint_name,
            job=new_guardian.job,
            note=new_guardian.note,
            contacts=contacts,
        )
        await self._parent_guardians.add(parent_guardian)
        return parent_guardian
