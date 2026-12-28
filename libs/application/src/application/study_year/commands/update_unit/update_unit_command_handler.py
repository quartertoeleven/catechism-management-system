"""Handler for the update unit command."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year import (
    GradeRepository,
    UnitCatechistNotFoundError,
    UnitGradeNotFoundError,
    UnitNotFoundError,
    UnitRepository,
    normalize_catechist_ids,
)

from application.common.audit import CurrentActor, resolve_actor_names
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.update_unit.update_unit_command import (
    UpdateUnitCommand,
    UpdateUnitResult,
)
from application.study_year.unit_views import UnitView


class UpdateUnitCommandHandler(
    RequestHandler[UpdateUnitCommand, UpdateUnitResult],
):
    """Update a unit and replace its assignments."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        grades: GradeRepository,
        units: UnitRepository,
        catechists: CatechistRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._grades = grades
        self._units = units
        self._catechists = catechists
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: UpdateUnitCommand,
    ) -> UpdateUnitResult:
        """Update an existing unit unless its study year is read-only."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        grade = await self._grades.get_by_code(request.grade_code)
        if grade is None or grade.study_year_id != study_year.id:
            raise UnitGradeNotFoundError(request.grade_code)

        catechist_ids = normalize_catechist_ids(request.catechist_ids)
        found = await self._catechists.get_many_by_ids(catechist_ids)
        active_by_id = {
            catechist.id: catechist for catechist in found if catechist.is_active
        }
        for catechist_id in catechist_ids:
            if catechist_id not in active_by_id:
                raise UnitCatechistNotFoundError(catechist_id)

        async with self._unit_of_work:
            existing = await self._units.get_by_code(request.unit_code)
            if (
                existing is None
                or existing.study_year_id != study_year.id
                or existing.grade_id != grade.id
            ):
                raise UnitNotFoundError(request.unit_code)

            updated = existing.update_details(
                name=request.name,
                catechist_ids=catechist_ids,
                actor_code=self._actor.code,
            )
            await self._units.update(updated)
            await self._unit_of_work.commit()

            actor_names = await resolve_actor_names(
                self._catechists,
                (updated.created_by, updated.updated_by),
            )
            return UpdateUnitResult(
                item=UnitView.from_entity(
                    updated,
                    grade=grade,
                    catechists=active_by_id,
                    created_by_name=_name_for(
                        actor_names,
                        updated.created_by,
                    ),
                    updated_by_name=_name_for(
                        actor_names,
                        updated.updated_by,
                    ),
                ),
            )


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
