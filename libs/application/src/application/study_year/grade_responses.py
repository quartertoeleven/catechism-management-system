"""Response models for grades."""

import uuid
from collections.abc import Iterable
from datetime import datetime
from typing import Self

from pydantic import BaseModel

from application.master_data.study_year_responses import StudyYearResponse
from application.master_data.study_year_views import StudyYearView
from application.study_year.grade_views import GradeView


class GradeResponse(BaseModel):
    """Grade returned by the API."""

    id: uuid.UUID
    code: str
    name: str
    leader_catechist_id: uuid.UUID
    vice_leader_catechist_id: uuid.UUID
    secretary_catechist_id: uuid.UUID | None
    treasurer_catechist_id: uuid.UUID | None
    leader_catechist_name: str | None = None
    vice_leader_catechist_name: str | None = None
    secretary_catechist_name: str | None = None
    treasurer_catechist_name: str | None = None
    unit_count: int = 0
    created_at: datetime
    updated_at: datetime
    created_by: str | None = None
    updated_by: str | None = None
    created_by_name: str | None = None
    updated_by_name: str | None = None

    @classmethod
    def from_view(cls, view: GradeView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
            leader_catechist_id=view.leader_catechist_id,
            vice_leader_catechist_id=view.vice_leader_catechist_id,
            secretary_catechist_id=view.secretary_catechist_id,
            treasurer_catechist_id=view.treasurer_catechist_id,
            leader_catechist_name=view.leader_catechist_name,
            vice_leader_catechist_name=view.vice_leader_catechist_name,
            secretary_catechist_name=view.secretary_catechist_name,
            treasurer_catechist_name=view.treasurer_catechist_name,
            unit_count=view.unit_count,
            created_at=view.created_at,
            updated_at=view.updated_at,
            created_by=view.created_by,
            updated_by=view.updated_by,
            created_by_name=view.created_by_name,
            updated_by_name=view.updated_by_name,
        )


class GradeListResponse(BaseModel):
    """Grades for a study year."""

    study_year: StudyYearResponse
    items: list[GradeResponse]

    @classmethod
    def from_views(
        cls,
        study_year: StudyYearView,
        views: Iterable[GradeView],
    ) -> Self:
        """Build a list response from use-case views."""
        return cls(
            study_year=StudyYearResponse.from_view(study_year),
            items=[GradeResponse.from_view(view) for view in views],
        )
