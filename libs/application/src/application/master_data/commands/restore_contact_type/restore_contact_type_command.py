"""Command restoring a soft-deleted contact type."""

from cqrs import Request, Response

from application.master_data.contact_type_views import ContactTypeView


class RestoreContactTypeResult(Response):
    """Contact type restored by the command."""

    item: ContactTypeView


class RestoreContactTypeCommand(Request[RestoreContactTypeResult]):
    """Ask to restore a soft-deleted contact type."""

    contact_type_code: str
