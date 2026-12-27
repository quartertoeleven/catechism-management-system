"""General schedule repository port."""

from __future__ import annotations

import uuid
from typing import Protocol

from domain.study_year.general_schedule import GeneralSchedule


class GeneralScheduleRepository(Protocol):
    """Read and write general schedules."""

    async def list_by_study_year(
        self,
        study_year_id: uuid.UUID,
    ) -> list[GeneralSchedule]:
        """Return schedules for a study year ordered by start time."""
        ...

    async def add(self, entity: GeneralSchedule) -> None:
        """Add a newly created general schedule."""
        ...

    async def get(self, schedule_id: uuid.UUID) -> GeneralSchedule | None:
        """Return the schedule with the given id, if any."""
        ...

    async def update(self, entity: GeneralSchedule) -> None:
        """Persist changes made to an existing general schedule."""
        ...

    async def delete(self, entity: GeneralSchedule) -> None:
        """Soft-delete an existing general schedule."""
        ...
