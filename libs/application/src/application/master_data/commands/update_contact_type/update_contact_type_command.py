"""Command updating a contact type."""

from cqrs import Request, Response

from application.master_data.contact_type_views import ContactTypeView


class UpdateContactTypeResult(Response):
    """Contact type updated by the command."""

    item: ContactTypeView


class UpdateContactTypeCommand(Request[UpdateContactTypeResult]):
    """Ask to update an existing contact type."""

    contact_type_code: str
    name: str
    icon_name: str | None = None
