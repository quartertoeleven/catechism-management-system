"""Command deleting a grade."""

import uuid

from cqrs import Request


class DeleteGradeCommand(Request[None]):
    """Ask to delete an existing grade in a study year."""

    study_year_code: str
    grade_id: uuid.UUID
