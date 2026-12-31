"""Query listing contact types."""

from cqrs import Request, Response

from application.master_data.contact_type_views import ContactTypeView


class ListContactTypesResult(Response):
    """Contact types returned by the list query."""

    items: list[ContactTypeView]


class ListContactTypesQuery(Request[ListContactTypesResult]):
    """Ask for every contact type."""

    include_inactive: bool = True
