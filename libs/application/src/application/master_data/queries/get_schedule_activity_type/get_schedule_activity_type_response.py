"""Response model for the get schedule activity type query."""

import uuid
from datetime import datetime
from typing import Self

from pydantic import BaseModel

from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeDetailView,
)


class ScheduleActivityTypeDetailResponse(BaseModel):
    """Schedule activity type detail returned by the API."""

    id: uuid.UUID
    code: str
    name: str
    color: str | None = None
    is_system: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime
    created_by: str | None = None
    updated_by: str | None = None
    created_by_name: str | None = None
    updated_by_name: str | None = None

    @classmethod
    def from_view(cls, view: ScheduleActivityTypeDetailView) -> Self:
        """Build a detail response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
            color=view.color,
            is_system=view.is_system,
            is_active=view.is_active,
            created_at=view.created_at,
            updated_at=view.updated_at,
            created_by=view.created_by,
            updated_by=view.updated_by,
            created_by_name=view.created_by_name,
            updated_by_name=view.updated_by_name,
        )
