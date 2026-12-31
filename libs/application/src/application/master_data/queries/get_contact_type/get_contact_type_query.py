"""Query fetching a contact type."""

from cqrs import Request, Response

from application.master_data.contact_type_views import ContactTypeDetailView


class GetContactTypeResult(Response):
    """Contact type detail returned by the query."""

    item: ContactTypeDetailView


class GetContactTypeQuery(Request[GetContactTypeResult]):
    """Ask for a single contact type."""

    contact_type_code: str
