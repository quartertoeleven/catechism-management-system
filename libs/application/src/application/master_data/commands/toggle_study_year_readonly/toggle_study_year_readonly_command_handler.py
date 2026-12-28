"""Handler for the toggle study year read-only command."""

from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.master_data import (
    StudyYearNotFoundError,
    StudyYearRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.toggle_study_year_readonly.toggle_study_year_readonly_command import (
    ToggleStudyYearReadonlyCommand,
    ToggleStudyYearReadonlyResult,
)
from application.master_data.study_year_views import StudyYearView


class ToggleStudyYearReadonlyCommandHandler(
    RequestHandler[ToggleStudyYearReadonlyCommand, ToggleStudyYearReadonlyResult],
):
    """Toggle a study year read-only flag and commit it."""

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
        request: ToggleStudyYearReadonlyCommand,
    ) -> ToggleStudyYearReadonlyResult:
        """Toggle the read-only flag of an existing study year."""
        at = datetime.now(UTC)

        async with self._unit_of_work:
            existing = await self._study_years.get_by_code(request.study_year_code)
            if existing is None:
                raise StudyYearNotFoundError(request.study_year_code)

            existing.ensure_can_toggle_readonly()
            updated = existing.toggle_readonly(
                actor_code=self._actor.code,
                at=at,
            )
            await self._study_years.update(updated)
            await self._unit_of_work.commit()

            return ToggleStudyYearReadonlyResult(
                item=StudyYearView.from_entity(updated),
            )
