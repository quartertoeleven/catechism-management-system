"""Schedule activity type domain entity."""

from __future__ import annotations

import uuid
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ScheduleActivityType:
    """Type of activity that can appear on a schedule."""

    id: uuid.UUID
    code: str
    name: str
    color: str | None
    is_system: bool
    is_active: bool
