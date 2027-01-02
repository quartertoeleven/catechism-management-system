"""Handler for the get student profile query."""

from __future__ import annotations

from cqrs import RequestHandler
from domain.directory.errors import StudentNotFoundError
from domain.directory.repositories import StudentRepository

from application.directory.queries.get_student_profile.get_student_profile_query import (
    GetStudentProfileQuery,
    GetStudentProfileResult,
)
from application.directory.student_views import StudentProfileView


class GetStudentProfileQueryHandler(
    RequestHandler[GetStudentProfileQuery, GetStudentProfileResult],
):
    """Read a full student profile by code."""

    def __init__(self, students: StudentRepository) -> None:
        self._students = students

    async def handle(
        self,
        request: GetStudentProfileQuery,
    ) -> GetStudentProfileResult:
        """Return the profile or report it as missing."""
        student = await self._students.get_by_code(request.student_code)
        if student is None:
            raise StudentNotFoundError(request.student_code)
        return GetStudentProfileResult(
            item=StudentProfileView.from_entity(student),
        )
