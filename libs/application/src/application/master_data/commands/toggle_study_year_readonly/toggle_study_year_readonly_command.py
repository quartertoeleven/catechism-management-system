"""Command toggling a study year read-only flag."""

import uuid

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearView


class ToggleStudyYearReadonlyResult(Response):
    """Study year with its read-only flag toggled."""

    item: StudyYearView


class ToggleStudyYearReadonlyCommand(Request[ToggleStudyYearReadonlyResult]):
    """Ask to toggle the read-only flag of a study year."""

    study_year_id: uuid.UUID
