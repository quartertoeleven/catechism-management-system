"""Query listing study years."""

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearView


class ListStudyYearsResult(Response):
    """Study years returned by the list query."""

    items: list[StudyYearView]


class ListStudyYearsQuery(Request[ListStudyYearsResult]):
    """Ask for every study year."""

    include_inactive: bool = True
