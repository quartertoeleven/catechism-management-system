"""Command deleting a schedule activity type."""

import uuid

from cqrs import Request


class DeleteScheduleActivityTypeCommand(Request[None]):
    """Ask to delete an existing schedule activity type."""

    activity_type_id: uuid.UUID
