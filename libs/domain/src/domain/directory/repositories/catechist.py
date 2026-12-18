"""Catechist repository port."""

from __future__ import annotations

import uuid
from collections.abc import Collection
from typing import Protocol

from domain.directory.catechist import Catechist


class CatechistRepository(Protocol):
    """Read and write catechists."""

    async def get(self, catechist_id: uuid.UUID) -> Catechist | None:
        """Return the catechist with the given id, if any."""
        ...

    async def get_many_by_ids(
        self,
        catechist_ids: Collection[uuid.UUID],
    ) -> list[Catechist]:
        """Return catechists matching the given ids."""
        ...

    async def get_many_by_codes(
        self,
        codes: Collection[str],
    ) -> list[Catechist]:
        """Return catechists matching the given codes."""
        ...

    async def list(
        self,
        *,
        include_inactive: bool = False,
        query: str | None = None,
        ids: Collection[uuid.UUID] | None = None,
    ) -> list[Catechist]:
        """Return filtered catechists ordered by name."""
        ...
