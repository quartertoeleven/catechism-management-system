"""Handler for the create student command."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Final

from cqrs import RequestHandler
from domain.directory.errors import StudentNotFoundError
from domain.directory.repositories import (
    StudentCodeCounterRepository,
    StudentRepository,
)
from domain.directory.student import Student, format_student_code
from domain.directory.validation import validate_patron_saint_day
from domain.master_data import StudyYearNotFoundError, StudyYearReadonlyError
from domain.master_data.repositories import StudyYearRepository

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.directory.commands.create_student.create_student_command import (
    CreateStudentCommand,
    CreateStudentResult,
)
from application.directory.student_views import StudentProfileView

CURRENT_STUDY_YEAR_LABEL: Final[str] = "current"


class CreateStudentCommandHandler(
    RequestHandler[CreateStudentCommand, CreateStudentResult],
):
    """Create an active student with a generated code and commit it."""

    def __init__(
        self,
        students: StudentRepository,
        study_years: StudyYearRepository,
        code_counters: StudentCodeCounterRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._students = students
        self._study_years = study_years
        self._code_counters = code_counters
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: CreateStudentCommand,
    ) -> CreateStudentResult:
        """Resolve the study year, allocate a code, and persist the student."""
        validate_patron_saint_day(
            request.patron_saint_day,
            request.patron_saint_month,
        )

        async with self._unit_of_work:
            study_year = (
                await self._study_years.get_by_code(request.study_year_code)
                if request.study_year_code is not None
                else await self._study_years.get_current()
            )
            if study_year is None:
                raise StudyYearNotFoundError(
                    request.study_year_code or CURRENT_STUDY_YEAR_LABEL
                )
            if study_year.is_readonly:
                raise StudyYearReadonlyError(study_year.id)

            sequence = await self._code_counters.next_sequence(study_year.id)
            code = format_student_code(
                study_year_code=study_year.code,
                sequence=sequence,
            )
            at = datetime.now(UTC)
            student = Student(
                id=uuid.uuid7(),
                is_active=True,
                is_deleted=False,
                created_at=at,
                updated_at=at,
                created_by=self._actor.code,
                updated_by=self._actor.code,
                code=code,
                saint_name=request.saint_name,
                first_name=request.first_name,
                middle_name=request.middle_name,
                last_name=request.last_name,
                gender=request.gender,
                date_of_birth=request.date_of_birth,
                patron_saint_day=request.patron_saint_day,
                patron_saint_month=request.patron_saint_month,
                contacts=(),
                parent_guardians=(),
            )

            await self._students.add(student)
            await self._unit_of_work.commit()

            reloaded = await self._students.get_by_code(code)
            if reloaded is None:
                raise StudentNotFoundError(code)
            return CreateStudentResult(
                item=StudentProfileView.from_entity(reloaded),
            )
