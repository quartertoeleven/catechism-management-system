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
        """Return the activity type with the given code, if any."""
        ...

    async def list(
        self,
        *,
        include_inactive: bool = False,
    ) -> list[ScheduleActivityType]:
        """Return activity types ordered by code."""
        ...

    async def create(
        self,
        *,
        code: str,
        name: str,
        color: str | None,
        actor_code: str,
    ) -> ScheduleActivityType:
        """Insert a new activity type and return it."""
        ...

    async def update(
        self,
        activity_type_id: uuid.UUID,
        *,
        name: str,
        color: str | None,
        actor_code: str,
    ) -> ScheduleActivityType | None:
        """Update an activity type; return None when it does not exist."""
        ...

    async def delete(
        self,
        activity_type_id: uuid.UUID,
        *,
        actor_code: str,
    ) -> ScheduleActivityType | None:
        """Mark an activity type as deleted; return None when it is missing."""
        ...
