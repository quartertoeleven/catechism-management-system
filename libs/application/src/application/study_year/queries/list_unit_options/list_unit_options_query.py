"""Query listing unit options for a study year."""

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearView
from application.study_year.unit_views import UnitOptionView


class ListUnitOptionsResult(Response):
    """Unit options returned by the query."""

    study_year: StudyYearView
    items: list[UnitOptionView]


class ListUnitOptionsQuery(Request[ListUnitOptionsResult]):
    """Ask for every active unit option in a study year."""

    study_year_code: str
