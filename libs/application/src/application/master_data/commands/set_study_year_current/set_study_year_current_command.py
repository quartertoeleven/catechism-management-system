"""Command setting a study year as current."""

import uuid

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearView


class SetStudyYearCurrentResult(Response):
    """Study year marked as current by the command."""

    item: StudyYearView


class SetStudyYearCurrentCommand(Request[SetStudyYearCurrentResult]):
    """Ask to set an existing study year as current."""

    study_year_id: uuid.UUID
