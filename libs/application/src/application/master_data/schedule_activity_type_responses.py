"""Response models for schedule activity type use cases."""

import uuid
from typing import Self

from pydantic import BaseModel

from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)


class ScheduleActivityTypeResponse(BaseModel):
    """Schedule activity type returned by the API."""

    id: uuid.UUID
    code: str
    name: str
    color: str | None = None
    is_system: bool
    is_active: bool

    @classmethod
    def from_view(cls, view: ScheduleActivityTypeView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
            color=view.color,
            is_system=view.is_system,
            is_active=view.is_active,
        )
