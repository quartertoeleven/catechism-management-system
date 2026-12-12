"""Command deleting a study year."""

import uuid

from cqrs import Request


class DeleteStudyYearCommand(Request[None]):
    """Ask to delete an existing study year."""

    study_year_id: uuid.UUID
