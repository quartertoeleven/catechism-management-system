"""Response models for general schedules."""

import uuid
from collections.abc import Iterable
from datetime import datetime
from typing import Self

from pydantic import BaseModel

from application.master_data.study_year_responses import StudyYearResponse
from application.master_data.study_year_views import StudyYearView
from application.study_year.general_schedule_views import GeneralScheduleView


class GeneralScheduleResponse(BaseModel):
    """General schedule returned by the API."""

    id: uuid.UUID
    schedule_activity_type_id: uuid.UUID
    schedule_activity_type_code: str
    schedule_activity_type_name: str
    schedule_activity_type_color: str | None
    name: str
    start_at: datetime
    end_at: datetime | None
    detail: str | None
    is_attendance_check: bool
    created_at: datetime
    updated_at: datetime
    created_by: str | None = None
    updated_by: str | None = None
    created_by_name: str | None = None
    updated_by_name: str | None = None

    @classmethod
    def from_view(cls, view: GeneralScheduleView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            schedule_activity_type_id=view.schedule_activity_type_id,
            schedule_activity_type_code=view.schedule_activity_type_code,
            schedule_activity_type_name=view.schedule_activity_type_name,
            schedule_activity_type_color=view.schedule_activity_type_color,
            name=view.name,
            start_at=view.start_at,
            end_at=view.end_at,
            detail=view.detail,
            is_attendance_check=view.is_attendance_check,
            created_at=view.created_at,
            updated_at=view.updated_at,
            created_by=view.created_by,
            updated_by=view.updated_by,
            created_by_name=view.created_by_name,
            updated_by_name=view.updated_by_name,
        )


class GeneralScheduleListResponse(BaseModel):
    """General schedules for a study year."""

    study_year: StudyYearResponse
    items: list[GeneralScheduleResponse]

    @classmethod
    def from_views(
        cls,
        study_year: StudyYearView,
        views: Iterable[GeneralScheduleView],
    ) -> Self:
        """Build a list response from use-case views."""
        return cls(
            study_year=StudyYearResponse.from_view(study_year),
            items=[GeneralScheduleResponse.from_view(view) for view in views],
        )
