"""Handler for the delete unit command."""

from cqrs import RequestHandler
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year import (
    UnitNotFoundError,
    UnitRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.delete_unit.delete_unit_command import (
    DeleteUnitCommand,
)


class DeleteUnitCommandHandler(
    RequestHandler[DeleteUnitCommand, None],
):
    """Soft-delete a unit and commit."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        units: UnitRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._units = units
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(self, request: DeleteUnitCommand) -> None:
        """Delete an existing unit unless its study year is read-only."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        async with self._unit_of_work:
            existing = await self._units.get_by_code(request.unit_code)
            if existing is None or existing.study_year_id != study_year.id:
                raise UnitNotFoundError(request.unit_code)

            deleted = existing.delete(actor_code=self._actor.code)
            await self._units.delete(deleted)
            await self._unit_of_work.commit()
