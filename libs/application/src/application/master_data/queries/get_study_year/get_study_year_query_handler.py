"""Handler for the get study year query."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import StudyYearNotFoundError, StudyYearRepository

from application.common.audit import resolve_actor_names
from application.master_data.queries.get_study_year.get_study_year_query import (
    GetStudyYearQuery,
    GetStudyYearResult,
)
from application.master_data.study_year_views import StudyYearDetailView


class GetStudyYearQueryHandler(
    RequestHandler[GetStudyYearQuery, GetStudyYearResult],
):
    """Read a single study year with audit metadata."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        catechists: CatechistRepository,
    ) -> None:
        self._study_years = study_years
        self._catechists = catechists

    async def handle(
        self,
        request: GetStudyYearQuery,
    ) -> GetStudyYearResult:
        """Return the study year or report it as missing."""
        row = await self._study_years.get_by_code(request.study_year_code)
        if row is None:
            raise StudyYearNotFoundError(request.study_year_code)

        names = await resolve_actor_names(
            self._catechists,
            (row.created_by, row.updated_by),
        )

        return GetStudyYearResult(
            item=StudyYearDetailView.from_entity(
                row,
                created_by_name=_name_for(names, row.created_by),
                updated_by_name=_name_for(names, row.updated_by),
            ),
        )


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
