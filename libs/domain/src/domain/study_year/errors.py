"""Study year domain errors."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Final

GENERAL_SCHEDULE_PERIOD_MESSAGE: Final[str] = (
    "General schedule end {end_at!s} is before start {start_at!s}."
)
GENERAL_SCHEDULE_NOT_FOUND_MESSAGE: Final[str] = (
    "General schedule {schedule_id!s} does not exist."
)


class GeneralSchedulePeriodError(Exception):
    """Raised when a general schedule ends before it starts."""

    def __init__(self, *, start_at: datetime, end_at: datetime) -> None:
        super().__init__(
            GENERAL_SCHEDULE_PERIOD_MESSAGE.format(
                start_at=start_at,
                end_at=end_at,
            )
        )
        self.start_at = start_at
        self.end_at = end_at


class GeneralScheduleNotFoundError(Exception):
    """Raised when the requested general schedule does not exist."""

    def __init__(self, schedule_id: uuid.UUID) -> None:
        super().__init__(
            GENERAL_SCHEDULE_NOT_FOUND_MESSAGE.format(schedule_id=schedule_id)
        )
        self.schedule_id = schedule_id
