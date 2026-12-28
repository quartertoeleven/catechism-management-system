"""Handler for the restore study year command."""

from cqrs import RequestHandler
from domain.master_data import StudyYearNotFoundError, StudyYearRepository

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.restore_study_year.restore_study_year_command import (
    RestoreStudyYearCommand,
    RestoreStudyYearResult,
)
from application.master_data.study_year_views import StudyYearView


class RestoreStudyYearCommandHandler(
    RequestHandler[RestoreStudyYearCommand, RestoreStudyYearResult],
):
    """Restore a soft-deleted study year and commit it."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: RestoreStudyYearCommand,
    ) -> RestoreStudyYearResult:
        """Restore a deleted study year without changing its other fields."""
        async with self._unit_of_work:
            existing = await self._study_years.get_by_code_including_deleted(
                request.study_year_code
            )
            if existing is None or not existing.is_deleted:
                raise StudyYearNotFoundError(request.study_year_code)

            restored = existing.restore(actor_code=self._actor.code)
            await self._study_years.restore(restored)
            await self._unit_of_work.commit()

            return RestoreStudyYearResult(
                item=StudyYearView.from_entity(restored),
            )
