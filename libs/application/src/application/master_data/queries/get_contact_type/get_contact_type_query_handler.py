"""Handler for the get contact type query."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import (
    ContactTypeNotFoundError,
    ContactTypeRepository,
)

from application.common.audit import resolve_actor_names
from application.master_data.contact_type_views import ContactTypeDetailView
from application.master_data.queries.get_contact_type.get_contact_type_query import (
    GetContactTypeQuery,
    GetContactTypeResult,
)


class GetContactTypeQueryHandler(
    RequestHandler[GetContactTypeQuery, GetContactTypeResult],
):
    """Read a single contact type with audit metadata."""

    def __init__(
        self,
        contact_types: ContactTypeRepository,
        catechists: CatechistRepository,
    ) -> None:
        self._contact_types = contact_types
        self._catechists = catechists

    async def handle(
        self,
        request: GetContactTypeQuery,
    ) -> GetContactTypeResult:
        """Return the contact type or report it as missing."""
        row = await self._contact_types.get_by_code(request.contact_type_code)
        if row is None:
            raise ContactTypeNotFoundError(request.contact_type_code)

        names = await resolve_actor_names(
            self._catechists,
            (row.created_by, row.updated_by),
        )

        return GetContactTypeResult(
            item=ContactTypeDetailView.from_entity(
                row,
                created_by_name=_name_for(names, row.created_by),
                updated_by_name=_name_for(names, row.updated_by),
            ),
        )


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
