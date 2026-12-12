"""Response models for the list study years query."""

from collections.abc import Iterable
from typing import Self

from pydantic import BaseModel

from application.master_data.study_year_responses import StudyYearResponse
from application.master_data.study_year_views import StudyYearView


class StudyYearListResponse(BaseModel):
    """Collection of study years."""

    items: list[StudyYearResponse]

    @classmethod
    def from_views(cls, views: Iterable[StudyYearView]) -> Self:
        """Build a list response from use-case views."""
        return cls(
            items=[StudyYearResponse.from_view(view) for view in views],
        )
