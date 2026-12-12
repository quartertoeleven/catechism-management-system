"""Response models for study year use cases."""

import uuid
from typing import Self

from pydantic import BaseModel

from application.master_data.study_year_views import StudyYearView


class StudyYearResponse(BaseModel):
    """Study year returned by the API."""

    id: uuid.UUID
    code: str
    name: str
    is_current: bool
    is_readonly: bool
    is_active: bool

    @classmethod
    def from_view(cls, view: StudyYearView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
            is_current=view.is_current,
            is_readonly=view.is_readonly,
            is_active=view.is_active,
        )
