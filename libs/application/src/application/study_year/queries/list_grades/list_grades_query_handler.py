"""Handler for the list grades query."""

import uuid

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year.grade import Grade
from domain.study_year.repositories import GradeRepository, UnitRepository

from application.common.audit import resolve_actor_names
from application.master_data.study_year_views import StudyYearView
from application.study_year.grade_views import GradeView
from application.study_year.queries.list_grades.list_grades_query import (
    ListGradesQuery,
    ListGradesResult,
)


class ListGradesQueryHandler(
    RequestHandler[ListGradesQuery, ListGradesResult],
):
    """Read grades for a study year."""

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
        request: ListGradesQuery,
    ) -> ListGradesResult:
        """Return every grade in the requested study year."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)

        grades = await self._grades.list_by_study_year(study_year.id)
        unit_counts = await self._units.count_by_grade_ids(
            [grade.id for grade in grades]
        )
        catechist_ids = _assigned_catechist_ids(grades)
        assigned = await self._catechists.get_many_by_ids(catechist_ids)
        catechist_names = {catechist.id: catechist.full_name for catechist in assigned}
        actor_names = await resolve_actor_names(
            self._catechists,
            (code for grade in grades for code in (grade.created_by, grade.updated_by)),
        )

        return ListGradesResult(
            study_year=StudyYearView.from_entity(study_year),
            items=[
                GradeView.from_entity(
                    grade,
                    catechist_names=catechist_names,
                    unit_count=unit_counts.get(grade.id, 0),
                    created_by_name=_name_for(actor_names, grade.created_by),
                    updated_by_name=_name_for(actor_names, grade.updated_by),
                )
                for grade in grades
            ],
        )


def _assigned_catechist_ids(grades: list[Grade]) -> set[uuid.UUID]:
    ids: set[uuid.UUID] = set()
    for grade in grades:
        ids.add(grade.leader_catechist_id)
        ids.add(grade.vice_leader_catechist_id)
        if grade.secretary_catechist_id is not None:
            ids.add(grade.secretary_catechist_id)
        if grade.treasurer_catechist_id is not None:
            ids.add(grade.treasurer_catechist_id)
    return ids


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
