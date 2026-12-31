"""Handler for the list contact types query."""

from cqrs import RequestHandler
from domain.master_data import ContactTypeRepository

from application.master_data.contact_type_views import ContactTypeView
from application.master_data.queries.list_contact_types.list_contact_types_query import (
    ListContactTypesQuery,
    ListContactTypesResult,
)


class ListContactTypesQueryHandler(
    RequestHandler[ListContactTypesQuery, ListContactTypesResult],
):
    """Read contact types from the repository."""

    def __init__(self, contact_types: ContactTypeRepository) -> None:
        self._contact_types = contact_types

    async def handle(
        self,
        request: ListContactTypesQuery,
    ) -> ListContactTypesResult:
        """Return every requested contact type."""
        rows = await self._contact_types.list(include_inactive=request.include_inactive)
        return ListContactTypesResult(
            items=[ContactTypeView.from_entity(row) for row in rows],
        )
