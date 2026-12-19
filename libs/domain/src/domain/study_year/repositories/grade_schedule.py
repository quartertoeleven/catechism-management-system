"""Grade schedule repository port."""

from __future__ import annotations

import uuid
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

    async def add(self, entity: GradeSchedule) -> None:
        """Add a newly created grade schedule."""
        ...

    async def get(self, schedule_id: uuid.UUID) -> GradeSchedule | None:
        """Return the grade schedule with the given id, if any."""
        ...

    async def update(self, entity: GradeSchedule) -> None:
        """Persist changes made to an existing grade schedule."""
        ...
