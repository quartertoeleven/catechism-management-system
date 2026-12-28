"""Command restoring a soft-deleted study year."""

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearView


class RestoreStudyYearResult(Response):
    """Study year restored by the command."""

    item: StudyYearView


class RestoreStudyYearCommand(Request[RestoreStudyYearResult]):
    """Ask to restore a soft-deleted study year."""

    study_year_code: str
