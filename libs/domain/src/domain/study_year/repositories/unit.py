"""Unit repository port."""

from __future__ import annotations

import uuid
from collections.abc import Collection
from datetime import datetime
from typing import Protocol

from domain.study_year.unit import Unit


class UnitRepository(Protocol):
    """Read and write units and their catechist assignments."""

    async def list_by_grade(self, grade_id: uuid.UUID) -> list[Unit]:
        """Return active units for a grade ordered by code."""
        ...

    async def list_by_study_year(
        self,
        study_year_id: uuid.UUID,
    ) -> list[Unit]:
        """Return active units for a study year ordered by code."""
        ...

    async def list_assigned_in_study_year(
        self,
        *,
        catechist_ids: Collection[uuid.UUID],
        study_year_id: uuid.UUID,
    ) -> list[Unit]:
        """Return active units assigned to catechists in a study year."""
        ...

    async def list_assigned_catechist_ids(
        self,
        *,
        study_year_id: uuid.UUID,
    ) -> set[uuid.UUID]:
        """Return catechist ids assigned to active units in a study year."""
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

    async def replace_catechist_assignments(
        self,
        *,
        study_year_id: uuid.UUID,
        catechist_id: uuid.UUID,
        unit_ids: Collection[uuid.UUID],
        updated_at: datetime,
        updated_by: str | None,
    ) -> None:
        """Replace a catechist's assignments in active study year units."""
        ...

    async def delete(self, entity: Unit) -> None:
        """Soft-delete a unit. Assignment rows stay."""
        ...

    async def restore(self, entity: Unit) -> None:
        """Clear the soft-delete marker of a unit."""
        ...
