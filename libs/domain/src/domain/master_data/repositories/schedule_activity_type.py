"""Schedule activity type repository port."""

from __future__ import annotations

import uuid
from typing import Protocol

from domain.master_data.schedule_activity_type import ScheduleActivityType


class ScheduleActivityTypeRepository(Protocol):
    """Read schedule activity types."""

    async def get(
        self,
        activity_type_id: uuid.UUID,
    ) -> ScheduleActivityType | None:
        """Return the activity type with the given id, if any."""
        ...

    async def list(
        self,
        *,
        include_inactive: bool = False,
    ) -> list[ScheduleActivityType]:
        """Return activity types ordered by code."""
        ...
