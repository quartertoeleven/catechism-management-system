"""Handler for the delete study year command."""

from cqrs import RequestHandler
from domain.master_data import (
    StudyYearNotFoundError,
    StudyYearRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.delete_study_year.delete_study_year_command import (
    DeleteStudyYearCommand,
)


class DeleteStudyYearCommandHandler(
    RequestHandler[DeleteStudyYearCommand, None],
):
    """Soft-delete a study year and commit it."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(self, request: DeleteStudyYearCommand) -> None:
        """Delete an existing study year unless it is locked."""
        async with self._unit_of_work:
            existing = await self._study_years.get_by_code(request.study_year_code)
            if existing is None:
                raise StudyYearNotFoundError(request.study_year_code)
            existing.ensure_can_be_deleted()

            deleted = existing.delete(actor_code=self._actor.code)
            await self._study_years.delete(deleted)
            await self._unit_of_work.commit()
