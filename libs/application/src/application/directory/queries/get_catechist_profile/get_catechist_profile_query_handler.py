"""Handler for the get catechist profile query."""

from cqrs import RequestHandler
from domain.directory.errors import CatechistNotFoundError
from domain.directory.repositories import CatechistRepository

from application.directory.catechist_views import CatechistProfileView
from application.directory.queries.get_catechist_profile.get_catechist_profile_query import (
    GetCatechistProfileQuery,
    GetCatechistProfileResult,
)


class GetCatechistProfileQueryHandler(
    RequestHandler[GetCatechistProfileQuery, GetCatechistProfileResult],
):
    """Read a full catechist profile by code."""

    def __init__(self, catechists: CatechistRepository) -> None:
        self._catechists = catechists

    async def handle(
        self,
        request: GetCatechistProfileQuery,
    ) -> GetCatechistProfileResult:
        """Return the profile or report it as missing."""
        catechist = await self._catechists.get_by_code(request.catechist_code)
        if catechist is None:
            raise CatechistNotFoundError(request.catechist_code)
        return GetCatechistProfileResult(
            item=CatechistProfileView.from_entity(catechist),
        )
