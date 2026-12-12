"""Command creating a study year."""

from cqrs import Request, Response

from application.master_data.study_year_views import StudyYearView


class CreateStudyYearResult(Response):
    """Study year created by the command."""

    item: StudyYearView


class CreateStudyYearCommand(Request[CreateStudyYearResult]):
    """Ask to create a new study year."""

    code: str
    name: str
