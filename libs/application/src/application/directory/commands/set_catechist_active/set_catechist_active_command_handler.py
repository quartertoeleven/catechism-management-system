"""Handler for the set catechist active command."""

from cqrs import RequestHandler
from domain.directory.errors import CatechistNotFoundError
from domain.directory.repositories import CatechistRepository

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.directory.commands.set_catechist_active.set_catechist_active_command import (
    SetCatechistActiveCommand,
)


class SetCatechistActiveCommandHandler(
    RequestHandler[SetCatechistActiveCommand, None],
):
    """Activate or deactivate an existing catechist."""

    def __init__(
        self,
        catechists: CatechistRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._catechists = catechists
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(self, request: SetCatechistActiveCommand) -> None:
        """Update a non-deleted catechist's active state."""
        async with self._unit_of_work:
            existing = await self._catechists.get(request.catechist_id)
            if existing is None:
                raise CatechistNotFoundError(request.catechist_id)

            updated = (
                existing.activate(actor_code=self._actor.code)
                if request.is_active
                else existing.deactivate(actor_code=self._actor.code)
            )
            await self._catechists.update(updated)
            await self._unit_of_work.commit()
