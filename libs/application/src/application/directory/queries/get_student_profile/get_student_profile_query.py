"""Query fetching a student profile."""

from __future__ import annotations

from cqrs import Request, Response

from application.directory.student_views import StudentProfileView


class GetStudentProfileResult(Response):
    """Student profile returned by the query."""

    item: StudentProfileView


class GetStudentProfileQuery(Request[GetStudentProfileResult]):
    """Ask for one student profile by code."""

    student_code: str
