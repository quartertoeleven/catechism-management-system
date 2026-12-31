"""Command deleting a contact type."""

from cqrs import Request


class DeleteContactTypeCommand(Request[None]):
    """Ask to delete an existing contact type."""

    contact_type_code: str
