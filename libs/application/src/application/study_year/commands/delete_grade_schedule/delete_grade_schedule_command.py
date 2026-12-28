"""Command deleting a grade schedule."""

import uuid

from cqrs import Request


class DeleteGradeScheduleCommand(Request[None]):
    """Ask to delete an existing grade schedule in a study year."""

    study_year_code: str
    grade_code: str
    schedule_id: uuid.UUID
