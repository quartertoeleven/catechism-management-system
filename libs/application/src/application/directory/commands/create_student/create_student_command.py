"""Command creating a student."""

from __future__ import annotations

from datetime import date

from cqrs import Request, Response
from domain.directory.enums import Gender

from application.directory.student_views import StudentProfileView


class CreateStudentResult(Response):
    """Student created by the command."""

    item: StudentProfileView


class CreateStudentCommand(Request[CreateStudentResult]):
    """Ask to create a new student."""

    study_year_code: str | None
    saint_name: str | None
    last_name: str
    middle_name: str | None
    first_name: str
    gender: Gender
    date_of_birth: date | None
    patron_saint_day: int | None
    patron_saint_month: int | None
