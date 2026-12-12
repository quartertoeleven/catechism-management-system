"""Handler for the list study years query."""

from cqrs import RequestHandler
from domain.master_data import StudyYearRepository

from application.master_data.queries.list_study_years.list_study_years_query import (
    ListStudyYearsQuery,
    ListStudyYearsResult,
)
from application.master_data.study_year_views import StudyYearView


class ListStudyYearsQueryHandler(
    RequestHandler[ListStudyYearsQuery, ListStudyYearsResult],
):
    """Read study years from the repository."""

    def __init__(self, study_years: StudyYearRepository) -> None:
        self._study_years = study_years

    async def handle(
        self,
        request: ListStudyYearsQuery,
    ) -> ListStudyYearsResult:
        """Return every requested study year."""
        rows = await self._study_years.list(include_inactive=request.include_inactive)
        return ListStudyYearsResult(
            items=[StudyYearView.from_entity(row) for row in rows]
        )
