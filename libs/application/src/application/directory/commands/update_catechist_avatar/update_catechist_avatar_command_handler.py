"""Handler for the update catechist avatar command."""

from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.directory.errors import CatechistNotFoundError
from domain.directory.repositories import CatechistRepository

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.directory.commands.update_catechist_avatar.update_catechist_avatar_command import (
    UpdateCatechistAvatarCommand,
)


class UpdateCatechistAvatarCommandHandler(
    RequestHandler[UpdateCatechistAvatarCommand, None],
):
    """Validate and persist a catechist avatar."""

    def __init__(
        self,
        catechists: CatechistRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._catechists = catechists
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(self, request: UpdateCatechistAvatarCommand) -> None:
        """Replace the avatar inside one unit of work."""
        async with self._unit_of_work:
            existing = await self._catechists.get_by_code(request.catechist_code)
            if existing is None:
                raise CatechistNotFoundError(request.catechist_code)

            updated = existing.update_avatar(
                avatar_data=request.avatar_data,
                actor_code=self._actor.code,
                at=datetime.now(UTC),
            )
            await self._catechists.update_avatar(updated)
            await self._unit_of_work.commit()
