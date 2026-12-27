"""Shared validated fields for grade schedule write requests."""

import uuid
from datetime import datetime

from domain.study_year.constants import GRADE_SCHEDULE_NAME_MAX_LENGTH
from pydantic import BaseModel, Field, field_validator


class GradeScheduleFields(BaseModel):
    """Validated editable fields of a grade schedule."""

    schedule_activity_type_id: uuid.UUID
    general_schedule_id: uuid.UUID | None = None
    name: str = Field(min_length=1, max_length=GRADE_SCHEDULE_NAME_MAX_LENGTH)
    start_at: datetime
    end_at: datetime | None = None
    detail: str | None = None
    is_attendance_check: bool = True

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value: object) -> object:
        """Trim the name before validation."""
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("detail", mode="before")
    @classmethod
    def normalize_detail(cls, value: object) -> object:
        """Trim the detail and drop empty values."""
        if not isinstance(value, str):
            return value
        normalized = value.strip()
        return normalized or None
