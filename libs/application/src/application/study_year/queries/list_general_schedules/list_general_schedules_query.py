"""Query listing general schedules for a study year."""

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearView
from application.study_year.general_schedule_views import GeneralScheduleView


class ListGeneralSchedulesResult(Response):
    """General schedules returned by the list query."""

    study_year: StudyYearView
    items: list[GeneralScheduleView]


class ListGeneralSchedulesQuery(Request[ListGeneralSchedulesResult]):
    """Ask for every general schedule in a study year."""

    study_year_code: str
