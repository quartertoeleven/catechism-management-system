"""Handler for the set study year current command."""

from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.master_data import (
    StudyYearNotFoundError,
    StudyYearRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.set_study_year_current.set_study_year_current_command import (
    SetStudyYearCurrentCommand,
    SetStudyYearCurrentResult,
)
from application.master_data.study_year_views import StudyYearView


class SetStudyYearCurrentCommandHandler(
    RequestHandler[SetStudyYearCurrentCommand, SetStudyYearCurrentResult],
):
    """Set a study year as current and commit it."""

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
        request: SetStudyYearCurrentCommand,
    ) -> SetStudyYearCurrentResult:
        """Set the requested study year as current, demoting the previous one."""
        at = datetime.now(UTC)

        async with self._unit_of_work:
            existing = await self._study_years.get_by_code(request.study_year_code)
            if existing is None:
                raise StudyYearNotFoundError(request.study_year_code)

            existing.ensure_can_be_set_current()
            if existing.is_current:
                return SetStudyYearCurrentResult(
                    item=StudyYearView.from_entity(existing),
                )

            current = await self._study_years.get_current()
            if current is not None and current.id != existing.id:
                demoted = current.clear_current(
                    actor_code=self._actor.code,
                    at=at,
                )
                await self._study_years.update(demoted)

            updated = existing.set_current(
                actor_code=self._actor.code,
                at=at,
            )
            await self._study_years.update(updated)
            await self._unit_of_work.commit()

            return SetStudyYearCurrentResult(
                item=StudyYearView.from_entity(updated),
            )
