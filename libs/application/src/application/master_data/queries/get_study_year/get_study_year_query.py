"""Query fetching a study year."""

import uuid

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearDetailView


class GetStudyYearResult(Response):
    """Study year detail returned by the query."""

    item: StudyYearDetailView


class GetStudyYearQuery(Request[GetStudyYearResult]):
    """Ask for a single study year."""

    study_year_id: uuid.UUID
