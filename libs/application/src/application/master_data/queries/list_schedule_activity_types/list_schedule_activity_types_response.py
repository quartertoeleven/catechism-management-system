"""Response models for the list schedule activity types query."""

from collections.abc import Iterable
from typing import Self

from pydantic import BaseModel

from application.master_data.schedule_activity_type_responses import (
    ScheduleActivityTypeResponse,
)
from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)


class ScheduleActivityTypeListResponse(BaseModel):
    """Collection of schedule activity types."""

    items: list[ScheduleActivityTypeResponse]

    @classmethod
    def from_views(cls, views: Iterable[ScheduleActivityTypeView]) -> Self:
        """Build a list response from use-case views."""
        return cls(
            items=[ScheduleActivityTypeResponse.from_view(view) for view in views],
        )
