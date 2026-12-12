"""Schedule activity type domain entity."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class ScheduleActivityType:
    """Type of activity that can appear on a schedule."""

    id: uuid.UUID
    code: str
    name: str
    color: str | None
    is_system: bool
    is_active: bool
    is_deleted: bool
    created_at: datetime
    updated_at: datetime
    created_by: str | None
    updated_by: str | None
