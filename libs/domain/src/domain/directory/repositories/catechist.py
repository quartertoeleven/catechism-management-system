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

    async def get_by_code(self, code: str) -> Catechist | None:
        """Return the non-deleted catechist with the given code and its contacts."""
        ...

    async def get_by_code_including_deleted(
        self,
        code: str,
    ) -> Catechist | None:
        """Return the catechist with the given code, including deleted rows."""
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
        is_active: bool | None = None,
        query: str | None = None,
        ids: Collection[uuid.UUID] | None = None,
        exclude_ids: Collection[uuid.UUID] | None = None,
        limit: int,
        offset: int = 0,
    ) -> list[Catechist]:
        """Return one filtered page of catechists ordered by name."""
        ...

    async def count(
        self,
        *,
        include_inactive: bool = False,
        is_active: bool | None = None,
        query: str | None = None,
        ids: Collection[uuid.UUID] | None = None,
        exclude_ids: Collection[uuid.UUID] | None = None,
    ) -> int:
        """Return the number of catechists matching the filters."""
        ...

    async def add(self, entity: Catechist) -> None:
        """Add a newly created catechist to the collection."""
        ...

    async def update(self, entity: Catechist) -> None:
        """Persist scalar changes made to an existing catechist."""
        ...

    async def update_profile(self, entity: Catechist) -> None:
        """Persist profile fields and reconcile the catechist's contacts."""
        ...

    async def get_avatar_by_code(self, code: str) -> bytes | None:
        """Return stored avatar bytes for the non-deleted catechist, if any."""
        ...

    async def update_avatar(self, entity: Catechist) -> None:
        """Persist avatar bytes and audit metadata."""
        ...
