"""Grade schedule repository port."""

from __future__ import annotations

import uuid
from collections.abc import Iterable
from typing import Protocol

from domain.study_year.grade_schedule import GradeSchedule


class GradeScheduleRepository(Protocol):
    """Read and write grade schedules."""

    async def list_by_grade(
        self,
        study_year_id: uuid.UUID,
        grade_id: uuid.UUID,
    ) -> list[GradeSchedule]:
        """Return schedules for a grade ordered by start time."""
        ...

    async def list_linked_by_general_ids(
        self,
        grade_id: uuid.UUID,
        general_schedule_ids: Iterable[uuid.UUID],
    ) -> dict[uuid.UUID, GradeSchedule]:
        """Return grade schedules linked to the given general schedules."""
        ...

    async def add(self, entity: GradeSchedule) -> None:
        """Add a newly created grade schedule."""
        ...

    async def get(self, schedule_id: uuid.UUID) -> GradeSchedule | None:
        """Return the grade schedule with the given id, if any."""
        ...

    async def list_by_general_schedule(
        self,
        study_year_id: uuid.UUID,
        general_schedule_id: uuid.UUID,
    ) -> list[GradeSchedule]:
        """Return non-deleted grade schedules linked to a general schedule."""
        ...

    async def update(self, entity: GradeSchedule) -> None:
        """Persist changes made to an existing grade schedule."""
        ...

    async def delete(self, entity: GradeSchedule) -> None:
        """Soft-delete an existing grade schedule."""
        ...
