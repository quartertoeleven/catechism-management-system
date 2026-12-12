"""Audit context and helpers shared by every write use case."""

from __future__ import annotations

import uuid
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Final

from domain.directory.repositories import CatechistRepository

SYSTEM_ACTOR_CODE: Final[str] = "system"

CURRENT_ACTOR_MISSING_MESSAGE: Final[str] = (
    "No authenticated catechist is associated with this request."
)
ACTOR_NOT_FOUND_MESSAGE: Final[str] = "Catechist {catechist_id} not found."


@dataclass(frozen=True, slots=True)
class CurrentActor:
    """Authenticated catechist acting on the current request."""

    catechist_id: uuid.UUID


class CurrentActorMissingError(Exception):
    """Raised when an audited write has no authenticated actor."""

    def __init__(self) -> None:
        super().__init__(CURRENT_ACTOR_MISSING_MESSAGE)


class ActorCatechistNotFoundError(Exception):
    """Raised when the authenticated catechist no longer exists."""

    def __init__(self, catechist_id: uuid.UUID) -> None:
        super().__init__(ACTOR_NOT_FOUND_MESSAGE.format(catechist_id=catechist_id))
        self.catechist_id = catechist_id


async def resolve_actor_code(
    actor: CurrentActor,
    catechists: CatechistRepository,
) -> str:
    """Return the catechist code recorded in audit columns."""
    catechist = await catechists.get(actor.catechist_id)
    if catechist is None:
        raise ActorCatechistNotFoundError(actor.catechist_id)
    return catechist.code


async def resolve_actor_names(
    catechists: CatechistRepository,
    codes: Iterable[str | None],
) -> dict[str, str]:
    """Map catechist codes to full names, skipping the system actor."""
    relevant = {code for code in codes if code and code != SYSTEM_ACTOR_CODE}
    if not relevant:
        return {}

    found = await catechists.get_many_by_codes(relevant)
    return {catechist.code: catechist.full_name for catechist in found}
