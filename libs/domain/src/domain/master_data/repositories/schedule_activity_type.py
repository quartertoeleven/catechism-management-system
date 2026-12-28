"""Schedule activity type repository port."""

from __future__ import annotations

import uuid
from typing import Protocol

from domain.master_data.schedule_activity_type import ScheduleActivityType


class ScheduleActivityTypeRepository(Protocol):
    """Read and write schedule activity types."""

    async def get(
        self,
        activity_type_id: uuid.UUID,
    ) -> ScheduleActivityType | None:
        """Return the activity type with the given id, if any."""
        ...

    async def get_by_code(self, code: str) -> ScheduleActivityType | None:
        """Return the active activity type with the given code, if any."""
        ...

    async def get_by_code_including_deleted(
        self,
        code: str,
    ) -> ScheduleActivityType | None:
        """Return the activity type with the given code, including deleted ones."""
        ...

    async def list(
        self,
        *,
        include_inactive: bool = False,
    ) -> list[ScheduleActivityType]:
        """Return activity types ordered by code."""
        ...

    async def add(self, entity: ScheduleActivityType) -> None:
        """Add a newly created activity type to the collection."""
        ...

    async def update(self, entity: ScheduleActivityType) -> None:
        """Persist changes made to an existing activity type."""
        ...

    async def delete(self, entity: ScheduleActivityType) -> None:
        """Soft-delete an activity type."""
        ...

    async def restore(self, entity: ScheduleActivityType) -> None:
        """Clear the soft-delete marker of an activity type."""
        ...
