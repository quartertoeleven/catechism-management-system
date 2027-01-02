"""Parent guardian relation repository port."""

from __future__ import annotations

import uuid
from typing import Protocol

from domain.master_data.parent_guardian_relation import ParentGuardianRelation


class ParentGuardianRelationRepository(Protocol):
    """Read and write parent guardian relations."""

    async def get(
        self,
        relation_id: uuid.UUID,
    ) -> ParentGuardianRelation | None:
        """Return the relation with the given id, if any."""
        ...

    async def get_by_code(self, code: str) -> ParentGuardianRelation | None:
        """Return the non-deleted relation with the given code, if any."""
        ...

    async def list(
        self,
        *,
        include_inactive: bool = False,
    ) -> list[ParentGuardianRelation]:
        """Return relations ordered by code."""
        ...

    async def add(self, entity: ParentGuardianRelation) -> None:
        """Add a newly created relation."""
        ...

    async def update(self, entity: ParentGuardianRelation) -> None:
        """Persist changes made to an existing relation."""
        ...
