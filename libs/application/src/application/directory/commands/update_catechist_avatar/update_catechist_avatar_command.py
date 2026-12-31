"""Command updating a catechist's avatar."""

from cqrs import Request


class UpdateCatechistAvatarCommand(Request[None]):
    """Ask to replace a catechist's stored avatar."""

    catechist_code: str
    avatar_data: bytes
