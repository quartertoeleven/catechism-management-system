"""Handler for the delete grade command."""

from cqrs import RequestHandler
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year import GradeNotFoundError, GradeRepository

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.delete_grade.delete_grade_command import (
    DeleteGradeCommand,
)


class DeleteGradeCommandHandler(
    RequestHandler[DeleteGradeCommand, None],
):
    """Soft-delete a grade and commit it."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        grades: GradeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._grades = grades
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(self, request: DeleteGradeCommand) -> None:
        """Delete an existing grade unless its study year is read-only."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        async with self._unit_of_work:
            existing = await self._grades.get_by_code(request.grade_code)
            if existing is None or existing.study_year_id != study_year.id:
                raise GradeNotFoundError(request.grade_code)

            deleted = existing.delete(actor_code=self._actor.code)
            await self._grades.delete(deleted)
            await self._unit_of_work.commit()
