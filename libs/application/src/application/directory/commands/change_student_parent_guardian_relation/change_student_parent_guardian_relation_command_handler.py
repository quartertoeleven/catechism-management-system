"""Handler for the change student parent guardian relation command."""

from __future__ import annotations

from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.directory.errors import StudentNotFoundError
from domain.directory.repositories import StudentRepository
from domain.master_data import (
    ParentGuardianRelationNotFoundError,
    ParentGuardianRelationRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.directory.commands.change_student_parent_guardian_relation.change_student_parent_guardian_relation_command import (
    ChangeStudentParentGuardianRelationCommand,
    ChangeStudentParentGuardianRelationResult,
)
from application.directory.student_views import StudentProfileView


class ChangeStudentParentGuardianRelationCommandHandler(
    RequestHandler[
        ChangeStudentParentGuardianRelationCommand,
        ChangeStudentParentGuardianRelationResult,
    ],
):
    """Update the relation stored on a student guardian link."""

    def __init__(
        self,
        students: StudentRepository,
        relations: ParentGuardianRelationRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._students = students
        self._relations = relations
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: ChangeStudentParentGuardianRelationCommand,
    ) -> ChangeStudentParentGuardianRelationResult:
        """Validate references and persist the relation change."""
        async with self._unit_of_work:
            student = await self._students.get_by_code(request.student_code)
            if student is None:
                raise StudentNotFoundError(request.student_code)

            relation = await self._relations.get(request.relation_id)
            if relation is None or not relation.is_active:
                raise ParentGuardianRelationNotFoundError(request.relation_id)

            at = datetime.now(UTC)
            updated = student.change_parent_guardian_relation(
                link_id=request.link_id,
                relation_id=relation.id,
                actor_code=self._actor.code,
                at=at,
            )
            await self._students.update(updated)
            await self._unit_of_work.commit()

            reloaded = await self._students.get_by_code(request.student_code)
            if reloaded is None:
                raise StudentNotFoundError(request.student_code)
            return ChangeStudentParentGuardianRelationResult(
                item=StudentProfileView.from_entity(reloaded),
            )
