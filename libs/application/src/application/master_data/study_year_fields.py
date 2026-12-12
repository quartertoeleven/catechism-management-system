"""Shared validated fields for study year write requests."""

from domain.master_data.constants import (
    CODE_MAX_LENGTH,
    CODE_PATTERN,
    NAME_MAX_LENGTH,
)
from pydantic import BaseModel, Field, field_validator


class StudyYearCodeFields(BaseModel):
    """Validated code of a study year."""

    code: str = Field(
        min_length=1,
        max_length=CODE_MAX_LENGTH,
        pattern=CODE_PATTERN,
    )

    @field_validator("code", mode="before")
    @classmethod
    def normalize_code(cls, value: object) -> object:
        """Trim and uppercase the code before validation."""
        if isinstance(value, str):
            return value.strip().upper()
        return value


class StudyYearDetailsFields(BaseModel):
    """Validated name of a study year."""

    name: str = Field(min_length=1, max_length=NAME_MAX_LENGTH)

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value: object) -> object:
        """Trim the name before validation."""
        if isinstance(value, str):
            return value.strip()
        return value
