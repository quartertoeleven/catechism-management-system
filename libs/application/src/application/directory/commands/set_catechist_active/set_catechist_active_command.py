"""Command setting a catechist's active state."""

import uuid

from cqrs import Request


class SetCatechistActiveCommand(Request[None]):
    """Ask to activate or deactivate an existing catechist."""

    catechist_id: uuid.UUID
    is_active: bool
