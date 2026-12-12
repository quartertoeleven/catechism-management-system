"""Command updating a study year."""

import uuid

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearView


class UpdateStudyYearResult(Response):
    """Study year updated by the command."""

    item: StudyYearView


class UpdateStudyYearCommand(Request[UpdateStudyYearResult]):
    """Ask to update an existing study year."""

    study_year_id: uuid.UUID
    name: str
