"""Handler for the update study year command."""

from cqrs import RequestHandler
from domain.master_data import (
    StudyYearNotFoundError,
    StudyYearRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.update_study_year.update_study_year_command import (
    UpdateStudyYearCommand,
    UpdateStudyYearResult,
)
from application.master_data.study_year_views import StudyYearView


class UpdateStudyYearCommandHandler(
    RequestHandler[UpdateStudyYearCommand, UpdateStudyYearResult],
):
    """Update a study year and commit it."""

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
        request: UpdateStudyYearCommand,
    ) -> UpdateStudyYearResult:
        """Update an existing study year or report it as missing."""
        async with self._unit_of_work:
            existing = await self._study_years.get_by_code(request.study_year_code)
            if existing is None:
                raise StudyYearNotFoundError(request.study_year_code)

            updated = existing.update_details(
                name=request.name,
                actor_code=self._actor.code,
            )
            await self._study_years.update(updated)
            await self._unit_of_work.commit()

            return UpdateStudyYearResult(
                item=StudyYearView.from_entity(updated),
            )
