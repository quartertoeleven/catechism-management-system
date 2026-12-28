"""Command deleting a grade."""

from cqrs import Request


class DeleteGradeCommand(Request[None]):
    """Ask to delete an existing grade in a study year."""

    study_year_code: str
    grade_code: str
