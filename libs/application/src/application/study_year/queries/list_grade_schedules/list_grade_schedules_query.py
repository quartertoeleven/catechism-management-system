"""Query listing grade schedules for a study year and grade."""

import uuid

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearView
from application.study_year.grade_schedule_views import GradeScheduleView


class ListGradeSchedulesResult(Response):
    """Grade schedules returned by the list query."""

    study_year: StudyYearView
    items: list[GradeScheduleView]


class ListGradeSchedulesQuery(Request[ListGradeSchedulesResult]):
    """Ask for every grade schedule for a grade in a study year."""

    study_year_code: str
    grade_id: uuid.UUID
