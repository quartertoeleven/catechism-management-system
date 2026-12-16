"""Shared validated fields for grade write requests."""

import uuid

from domain.study_year.constants import (
    GRADE_CODE_MAX_LENGTH,
    GRADE_CODE_PATTERN,
    GRADE_NAME_MAX_LENGTH,
)
from pydantic import BaseModel, Field, field_validator


class GradeFields(BaseModel):
    """Validated editable fields of a grade."""

    code: str = Field(
        min_length=1,
        max_length=GRADE_CODE_MAX_LENGTH,
        pattern=GRADE_CODE_PATTERN,
    )
    name: str = Field(min_length=1, max_length=GRADE_NAME_MAX_LENGTH)
    leader_catechist_id: uuid.UUID
    vice_leader_catechist_id: uuid.UUID
    secretary_catechist_id: uuid.UUID | None = None
    treasurer_catechist_id: uuid.UUID | None = None

    @field_validator("code", mode="before")
    @classmethod
    def normalize_code(cls, value: object) -> object:
        """Trim and uppercase the grade code suffix before validation."""
        if isinstance(value, str):
            return value.strip().upper()
        return value

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value: object) -> object:
        """Trim the name before validation."""
        if isinstance(value, str):
            return value.strip()
        return value
