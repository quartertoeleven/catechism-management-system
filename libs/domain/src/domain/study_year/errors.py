"""Study year domain errors."""

from __future__ import annotations

from datetime import datetime
from typing import Final

GENERAL_SCHEDULE_PERIOD_MESSAGE: Final[str] = (
    "General schedule end {end_at!s} is before start {start_at!s}."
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
