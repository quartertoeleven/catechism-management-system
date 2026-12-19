"""Query fetching a grade schedule."""

import uuid

from cqrs import Request, Response

from application.study_year.grade_schedule_views import GradeScheduleView


class GetGradeScheduleResult(Response):
    """Grade schedule returned by the get query."""

    item: GradeScheduleView


class GetGradeScheduleQuery(Request[GetGradeScheduleResult]):
    """Ask for a single grade schedule in a grade of a study year."""

    study_year_code: str
    grade_id: uuid.UUID
    schedule_id: uuid.UUID
