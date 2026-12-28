"""Command deleting a general schedule."""

import uuid

from cqrs import Request


class DeleteGeneralScheduleCommand(Request[None]):
    """Ask to delete an existing general schedule in a study year."""

    study_year_code: str
    schedule_id: uuid.UUID
