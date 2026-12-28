"""Shared validated fields for unit write requests."""

import uuid

from domain.study_year.constants import (
    UNIT_CODE_MAX_LENGTH,
    UNIT_CODE_PATTERN,
    UNIT_NAME_MAX_LENGTH,
)
from pydantic import BaseModel, Field, field_validator


class UnitDetailsFields(BaseModel):
    """Validated editable fields of a unit."""

    name: str = Field(min_length=1, max_length=UNIT_NAME_MAX_LENGTH)
    catechist_ids: list[uuid.UUID] = Field(default_factory=list)

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value: object) -> object:
        """Trim the name before validation."""
        if isinstance(value, str):
            return value.strip()
        return value


class UnitFields(UnitDetailsFields):
    """Validated create fields, including unit code suffix."""

    code: str = Field(
        min_length=1,
        max_length=UNIT_CODE_MAX_LENGTH,
        pattern=UNIT_CODE_PATTERN,
    )

    @field_validator("code", mode="before")
    @classmethod
    def normalize_code(cls, value: object) -> object:
        """Trim and uppercase the unit code suffix before validation."""
        if isinstance(value, str):
            return value.strip().upper()
        return value
