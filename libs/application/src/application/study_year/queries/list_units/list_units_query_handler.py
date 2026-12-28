"""Handler for the list units query."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year import (
    GradeRepository,
    UnitGradeNotFoundError,
    UnitRepository,
)

from application.common.audit import resolve_actor_names
from application.master_data.study_year_views import StudyYearView
from application.study_year.grade_views import GradeView
from application.study_year.queries.list_units.list_units_query import (
    ListUnitsQuery,
    ListUnitsResult,
)
from application.study_year.unit_views import UnitView


class ListUnitsQueryHandler(
    RequestHandler[ListUnitsQuery, ListUnitsResult],
):
    """Read units for a grade in a study year."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        grades: GradeRepository,
        units: UnitRepository,
        catechists: CatechistRepository,
    ) -> None:
        self._study_years = study_years
        self._grades = grades
        self._units = units
        self._catechists = catechists

    async def handle(
        self,
        request: ListUnitsQuery,
    ) -> ListUnitsResult:
        """Return every unit in the requested grade."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)

        grade = await self._grades.get_by_code(request.grade_code)
        if grade is None or grade.study_year_id != study_year.id:
            raise UnitGradeNotFoundError(request.grade_code)

        units = await self._units.list_by_grade(grade.id)
        catechist_ids = {
            catechist_id for unit in units for catechist_id in unit.catechist_ids
        }
        assigned = await self._catechists.get_many_by_ids(catechist_ids)
        catechists_by_id = {catechist.id: catechist for catechist in assigned}
        actor_names = await resolve_actor_names(
            self._catechists,
            (code for unit in units for code in (unit.created_by, unit.updated_by)),
        )

        return ListUnitsResult(
            study_year=StudyYearView.from_entity(study_year),
            grade=GradeView.from_entity(grade),
            items=[
                UnitView.from_entity(
                    unit,
                    grade=grade,
                    catechists=catechists_by_id,
                    created_by_name=_name_for(actor_names, unit.created_by),
                    updated_by_name=_name_for(actor_names, unit.updated_by),
                )
                for unit in units
            ],
        )


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
