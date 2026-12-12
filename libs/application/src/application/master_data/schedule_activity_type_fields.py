"""Shared validated fields for schedule activity type write requests."""

from domain.master_data.constants import (
    CODE_MAX_LENGTH,
    CODE_PATTERN,
    COLOR_HEX_PATTERN,
    NAME_MAX_LENGTH,
)
from pydantic import BaseModel, Field, field_validator


class ScheduleActivityTypeCodeFields(BaseModel):
    """Validated code of a schedule activity type."""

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


class ScheduleActivityTypeDetailsFields(BaseModel):
    """Validated name and color of a schedule activity type."""

    name: str = Field(min_length=1, max_length=NAME_MAX_LENGTH)
    color: str | None = Field(default=None, pattern=COLOR_HEX_PATTERN)

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value: object) -> object:
        """Trim the name before validation."""
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("color", mode="before")
    @classmethod
    def normalize_color(cls, value: object) -> object:
        """Trim the color, drop a leading hash and lowercase it."""
        if not isinstance(value, str):
            return value
        normalized = value.strip().removeprefix("#").lower()
        return normalized or None
