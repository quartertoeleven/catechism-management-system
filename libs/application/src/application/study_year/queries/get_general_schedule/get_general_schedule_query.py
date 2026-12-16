"""Query fetching a general schedule."""

import uuid

from cqrs import Request, Response

from application.study_year.general_schedule_views import GeneralScheduleView


class GetGeneralScheduleResult(Response):
    """General schedule returned by the get query."""

    item: GeneralScheduleView


class GetGeneralScheduleQuery(Request[GetGeneralScheduleResult]):
    """Ask for a single general schedule in a study year."""

    study_year_code: str
    schedule_id: uuid.UUID
