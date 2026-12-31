"""Handler for the list unit options query."""

from cqrs import RequestHandler
from domain.master_data.errors import StudyYearNotFoundError
from domain.master_data.repositories import StudyYearRepository
from domain.study_year.repositories import GradeRepository, UnitRepository

from application.master_data.study_year_views import StudyYearView
from application.study_year.queries.list_unit_options.list_unit_options_query import (
    ListUnitOptionsQuery,
    ListUnitOptionsResult,
)
from application.study_year.unit_views import UnitOptionView


class ListUnitOptionsQueryHandler(
    RequestHandler[ListUnitOptionsQuery, ListUnitOptionsResult],
):
    """Read active units and their grades in a study year."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        grades: GradeRepository,
        units: UnitRepository,
    ) -> None:
        self._study_years = study_years
        self._grades = grades
        self._units = units

    async def handle(
        self,
        request: ListUnitOptionsQuery,
    ) -> ListUnitOptionsResult:
        """Return active units in the requested study year."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)

        grades = await self._grades.list_by_study_year(study_year.id)
        grades_by_id = {grade.id: grade for grade in grades}
        units = await self._units.list_by_study_year(study_year.id)

        return ListUnitOptionsResult(
            study_year=StudyYearView.from_entity(study_year),
            items=[
                UnitOptionView.from_entity(unit, grades_by_id[unit.grade_id])
                for unit in units
                if unit.grade_id in grades_by_id
            ],
        )
