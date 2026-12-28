"""Query listing units for a grade."""

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearView
from application.study_year.grade_views import GradeView
from application.study_year.unit_views import UnitView


class ListUnitsResult(Response):
    """Units returned by the list query."""

    study_year: StudyYearView
    grade: GradeView
    items: list[UnitView]


class ListUnitsQuery(Request[ListUnitsResult]):
    """Ask for every unit in a grade."""

    study_year_code: str
    grade_code: str
