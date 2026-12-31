"""Handler for the set catechist units command."""

from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.directory.errors import (
    CatechistInactiveError,
    CatechistNotFoundError,
)
from domain.directory.repositories import CatechistRepository
from domain.master_data.errors import StudyYearNotFoundError
from domain.master_data.repositories import StudyYearRepository
from domain.study_year.errors import UnitNotFoundError
from domain.study_year.repositories import UnitRepository

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.set_catechist_units.set_catechist_units_command import (
    SetCatechistUnitsCommand,
)


class SetCatechistUnitsCommandHandler(
    RequestHandler[SetCatechistUnitsCommand, None],
):
    """Replace a catechist's assignments in active study year units."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        catechists: CatechistRepository,
        units: UnitRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._catechists = catechists
        self._units = units
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(self, request: SetCatechistUnitsCommand) -> None:
        """Validate references and replace assignments atomically."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        catechist = await self._catechists.get(request.catechist_id)
        if catechist is None:
            raise CatechistNotFoundError(request.catechist_id)
        if not catechist.is_active:
            raise CatechistInactiveError(request.catechist_id)

        requested_unit_ids = tuple(sorted(set(request.unit_ids)))
        available_units = await self._units.list_by_study_year(study_year.id)
        available_ids = {unit.id for unit in available_units}
        for unit_id in requested_unit_ids:
            if unit_id not in available_ids:
                raise UnitNotFoundError(unit_id)

        at = datetime.now(UTC)
        async with self._unit_of_work:
            await self._units.replace_catechist_assignments(
                study_year_id=study_year.id,
                catechist_id=catechist.id,
                unit_ids=requested_unit_ids,
                updated_at=at,
                updated_by=self._actor.code,
            )
            await self._unit_of_work.commit()
