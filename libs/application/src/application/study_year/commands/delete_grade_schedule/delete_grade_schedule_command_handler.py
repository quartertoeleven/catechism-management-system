"""Handler for the delete grade schedule command."""

from cqrs import RequestHandler
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year import (
    GradeNotFoundError,
    GradeRepository,
    GradeScheduleNotFoundError,
    GradeScheduleRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.delete_grade_schedule.delete_grade_schedule_command import (
    DeleteGradeScheduleCommand,
)


class DeleteGradeScheduleCommandHandler(
    RequestHandler[DeleteGradeScheduleCommand, None],
):
    """Soft-delete a grade schedule and commit it."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        grades: GradeRepository,
        grade_schedules: GradeScheduleRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._grades = grades
        self._grade_schedules = grade_schedules
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(self, request: DeleteGradeScheduleCommand) -> None:
        """Delete an existing schedule unless its study year is read-only."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        grade = await self._grades.get_by_code(request.grade_code)
        if grade is None or grade.study_year_id != study_year.id:
            raise GradeNotFoundError(request.grade_code)

        async with self._unit_of_work:
            existing = await self._grade_schedules.get(request.schedule_id)
            if existing is None or (
                existing.study_year_id != study_year.id or existing.grade_id != grade.id
            ):
                raise GradeScheduleNotFoundError(request.schedule_id)

            deleted = existing.delete(actor_code=self._actor.code)
            await self._grade_schedules.delete(deleted)
            await self._unit_of_work.commit()
