"""Handler for the remove student parent guardian command."""

from __future__ import annotations

from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.directory.errors import StudentNotFoundError
from domain.directory.repositories import StudentRepository

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.directory.commands.remove_student_parent_guardian.remove_student_parent_guardian_command import (
    RemoveStudentParentGuardianCommand,
    RemoveStudentParentGuardianResult,
)
from application.directory.student_views import StudentProfileView


class RemoveStudentParentGuardianCommandHandler(
    RequestHandler[
        RemoveStudentParentGuardianCommand,
        RemoveStudentParentGuardianResult,
    ],
):
    """Soft-delete a student guardian link and keep the shared guardian."""

    def __init__(
        self,
        students: StudentRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._students = students
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: RemoveStudentParentGuardianCommand,
    ) -> RemoveStudentParentGuardianResult:
        """Remove the link from the student and commit."""
        async with self._unit_of_work:
            student = await self._students.get_by_code(request.student_code)
            if student is None:
                raise StudentNotFoundError(request.student_code)

            updated = student.remove_parent_guardian(
                link_id=request.link_id,
                actor_code=self._actor.code,
                at=datetime.now(UTC),
            )
            await self._students.update(updated)
            await self._unit_of_work.commit()

            reloaded = await self._students.get_by_code(request.student_code)
            if reloaded is None:
                raise StudentNotFoundError(request.student_code)
            return RemoveStudentParentGuardianResult(
                item=StudentProfileView.from_entity(reloaded),
            )
