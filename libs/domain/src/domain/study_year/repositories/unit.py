"""Unit repository port."""

from __future__ import annotations

import uuid
from typing import Protocol

from domain.study_year.unit import Unit


class UnitRepository(Protocol):
    """Read and write units and their catechist assignments."""

    async def list_by_grade(self, grade_id: uuid.UUID) -> list[Unit]:
        """Return active units for a grade ordered by code."""
        ...

    async def count_by_grade_ids(
        self,
        grade_ids: list[uuid.UUID],
    ) -> dict[uuid.UUID, int]:
        """Return active unit counts keyed by grade id."""
        ...

    async def get(self, unit_id: uuid.UUID) -> Unit | None:
        """Return the unit with the given id, if any."""
        ...

    async def get_by_code(self, unit_code: str) -> Unit | None:
        """Return the active unit with the given code, if any."""
        ...

    async def get_by_code_including_deleted(
        self,
        unit_code: str,
    ) -> Unit | None:
        """Return the unit with the given code, including soft-deleted ones."""
        ...

    async def add(self, entity: Unit) -> None:
        """Add a newly created unit with its assignments."""
        ...

    async def update(self, entity: Unit) -> None:
        """Persist unit changes and replace its assignments."""
        ...

    async def delete(self, entity: Unit) -> None:
        """Soft-delete a unit. Assignment rows stay."""
        ...

    async def restore(self, entity: Unit) -> None:
        """Clear the soft-delete marker of a unit."""
        ...
