"""Parent guardian repository port."""

from __future__ import annotations

import uuid
from typing import Protocol

from domain.directory.parent_guardian import ParentGuardian


class ParentGuardianRepository(Protocol):
    """Read and write shared parent guardians."""

    async def get(self, parent_guardian_id: uuid.UUID) -> ParentGuardian | None:
        """Return the parent guardian with the given id, if any."""
        ...

    async def list(
        self,
        *,
        query: str | None = None,
        limit: int,
        offset: int = 0,
    ) -> list[ParentGuardian]:
        """Return one filtered page of parent guardians ordered by name."""
        ...

    async def count(self, *, query: str | None = None) -> int:
        """Return the number of parent guardians matching the filters."""
        ...

    async def add(self, entity: ParentGuardian) -> None:
        """Add a newly created parent guardian."""
        ...

    async def update(self, entity: ParentGuardian) -> None:
        """Persist profile fields and contacts of an existing parent guardian."""
        ...
