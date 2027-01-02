"""Handler for the list parent guardian students query."""

from __future__ import annotations

from cqrs import RequestHandler
from domain.directory.errors import ParentGuardianNotFoundError
from domain.directory.repositories import ParentGuardianRepository, StudentRepository

from application.directory.queries.list_parent_guardian_students.list_parent_guardian_students_query import (
    ListParentGuardianStudentsQuery,
    ListParentGuardianStudentsResult,
)
from application.directory.student_views import StudentView


class ListParentGuardianStudentsQueryHandler(
    RequestHandler[
        ListParentGuardianStudentsQuery,
        ListParentGuardianStudentsResult,
    ],
):
    """Read students linked to a parent guardian."""

    def __init__(
        self,
        parent_guardians: ParentGuardianRepository,
        students: StudentRepository,
    ) -> None:
        self._parent_guardians = parent_guardians
        self._students = students

    async def handle(
        self,
        request: ListParentGuardianStudentsQuery,
    ) -> ListParentGuardianStudentsResult:
        """Return students linked to the requested parent guardian."""
        parent_guardian = await self._parent_guardians.get(
            request.parent_guardian_id,
        )
        if parent_guardian is None:
            raise ParentGuardianNotFoundError(request.parent_guardian_id)

        rows = await self._students.list_by_parent_guardian(
            request.parent_guardian_id,
        )
        return ListParentGuardianStudentsResult(
            items=[StudentView.from_entity(row) for row in rows],
        )
