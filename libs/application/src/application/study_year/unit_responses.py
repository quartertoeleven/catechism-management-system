"""Response models for units."""

import uuid
from collections.abc import Iterable
from datetime import datetime
from typing import Self

from pydantic import BaseModel

from application.master_data.study_year_responses import StudyYearResponse
from application.master_data.study_year_views import StudyYearView
from application.study_year.grade_responses import GradeResponse
from application.study_year.grade_views import GradeView
from application.study_year.unit_views import (
    UnitCatechistView,
    UnitOptionView,
    UnitView,
)


class UnitCatechistResponse(BaseModel):
    """Assigned catechist returned inside a unit."""

    id: uuid.UUID
    code: str
    full_name: str
    title_name: str | None
    saint_name: str | None

    @classmethod
    def from_view(cls, view: UnitCatechistView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            full_name=view.full_name,
            title_name=view.title_name,
            saint_name=view.saint_name,
        )


class UnitResponse(BaseModel):
    """Unit returned by the API."""

    id: uuid.UUID
    code: str
    name: str
    grade_id: uuid.UUID
    grade_code: str
    grade_name: str
    catechist_ids: list[uuid.UUID]
    catechists: list[UnitCatechistResponse]
    created_at: datetime
    updated_at: datetime
    created_by: str | None = None
    updated_by: str | None = None
    created_by_name: str | None = None
    updated_by_name: str | None = None

    @classmethod
    def from_view(cls, view: UnitView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
            grade_id=view.grade_id,
            grade_code=view.grade_code,
            grade_name=view.grade_name,
            catechist_ids=list(view.catechist_ids),
            catechists=[
                UnitCatechistResponse.from_view(item) for item in view.catechists
            ],
            created_at=view.created_at,
            updated_at=view.updated_at,
            created_by=view.created_by,
            updated_by=view.updated_by,
            created_by_name=view.created_by_name,
            updated_by_name=view.updated_by_name,
        )


class UnitListResponse(BaseModel):
    """Units for a grade in a study year."""

    study_year: StudyYearResponse
    grade: GradeResponse
    items: list[UnitResponse]

    @classmethod
    def from_views(
        cls,
        study_year: StudyYearView,
        grade: GradeView,
        views: Iterable[UnitView],
    ) -> Self:
        """Build a list response from use-case views."""
        return cls(
            study_year=StudyYearResponse.from_view(study_year),
            grade=GradeResponse.from_view(grade),
            items=[UnitResponse.from_view(view) for view in views],
        )


class UnitOptionResponse(BaseModel):
    """Selectable active unit returned by the API."""

    id: uuid.UUID
    code: str
    name: str
    grade_code: str
    grade_name: str

    @classmethod
    def from_view(cls, view: UnitOptionView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
            grade_code=view.grade_code,
            grade_name=view.grade_name,
        )


class UnitOptionListResponse(BaseModel):
    """Active unit options for a study year."""

    study_year: StudyYearResponse
    items: list[UnitOptionResponse]

    @classmethod
    def from_views(
        cls,
        study_year: StudyYearView,
        views: Iterable[UnitOptionView],
    ) -> Self:
        """Build a list response from use-case views."""
        return cls(
            study_year=StudyYearResponse.from_view(study_year),
            items=[UnitOptionResponse.from_view(view) for view in views],
        )
