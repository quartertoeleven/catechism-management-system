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
