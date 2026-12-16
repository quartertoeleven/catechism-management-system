"""Query listing grades for a study year."""

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearView
from application.study_year.grade_views import GradeView


class ListGradesResult(Response):
    """Grades returned by the list query."""

    study_year: StudyYearView
    items: list[GradeView]


class ListGradesQuery(Request[ListGradesResult]):
    """Ask for every grade in a study year."""

    study_year_code: str
