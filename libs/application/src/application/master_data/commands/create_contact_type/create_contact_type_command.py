"""Command creating a contact type."""

from cqrs import Request, Response

from application.master_data.contact_type_views import ContactTypeView


class CreateContactTypeResult(Response):
    """Contact type created by the command."""

    item: ContactTypeView


class CreateContactTypeCommand(Request[CreateContactTypeResult]):
    """Ask to create a new contact type."""

    code: str
    name: str
    icon_name: str | None = None
