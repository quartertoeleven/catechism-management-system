"""Handler for the get catechist avatar query."""

from cqrs import RequestHandler
from domain.directory.errors import (
    CatechistAvatarNotFoundError,
    CatechistNotFoundError,
)
from domain.directory.repositories import CatechistRepository

from application.directory.queries.get_catechist_avatar.get_catechist_avatar_query import (
    GetCatechistAvatarQuery,
    GetCatechistAvatarResult,
)


class GetCatechistAvatarQueryHandler(
    RequestHandler[GetCatechistAvatarQuery, GetCatechistAvatarResult],
):
    """Read a catechist avatar by code."""

    def __init__(self, catechists: CatechistRepository) -> None:
        self._catechists = catechists

    async def handle(
        self,
        request: GetCatechistAvatarQuery,
    ) -> GetCatechistAvatarResult:
        """Return the avatar or report which lookup step failed."""
        catechist = await self._catechists.get_by_code(request.catechist_code)
        if catechist is None:
            raise CatechistNotFoundError(request.catechist_code)

        avatar_data = await self._catechists.get_avatar_by_code(request.catechist_code)
        if avatar_data is None:
            raise CatechistAvatarNotFoundError(request.catechist_code)

        return GetCatechistAvatarResult(avatar_data=avatar_data)
