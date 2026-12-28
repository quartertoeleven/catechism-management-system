"""Command restoring a soft-deleted grade."""

from cqrs import Request, Response

from application.study_year.grade_views import GradeView


class RestoreGradeResult(Response):
    """Grade restored by the command."""

    item: GradeView


class RestoreGradeCommand(Request[RestoreGradeResult]):
    """Ask to restore a soft-deleted grade in a study year."""

    study_year_code: str
    grade_code: str
