"""Command clearing a catechist's avatar."""

from cqrs import Request


class ClearCatechistAvatarCommand(Request[None]):
    """Ask to remove a catechist's stored avatar."""

    catechist_code: str
