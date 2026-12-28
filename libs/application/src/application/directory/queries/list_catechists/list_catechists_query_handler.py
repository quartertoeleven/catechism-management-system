"""Handler for the list catechists query."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository

from application.directory.catechist_views import CatechistView
from application.directory.queries.list_catechists.list_catechists_query import (
    ListCatechistsQuery,
    ListCatechistsResult,
)


class ListCatechistsQueryHandler(
    RequestHandler[ListCatechistsQuery, ListCatechistsResult],
):
    """Read catechists from the repository."""

    def __init__(self, catechists: CatechistRepository) -> None:
        self._catechists = catechists

    async def handle(
        self,
        request: ListCatechistsQuery,
    ) -> ListCatechistsResult:
        """Return every requested catechist."""
        rows = await self._catechists.list(
            include_inactive=request.include_inactive,
            query=request.query,
            ids=request.ids,
        )
        return ListCatechistsResult(
            items=[CatechistView.from_entity(row) for row in rows],
        )
