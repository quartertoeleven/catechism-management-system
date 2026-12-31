"""Shared validated fields for contact type write requests."""

from domain.master_data.constants import (
    CODE_MAX_LENGTH,
    CODE_PATTERN,
    ICON_NAME_MAX_LENGTH,
    NAME_MAX_LENGTH,
)
from pydantic import BaseModel, Field, field_validator


class ContactTypeCodeFields(BaseModel):
    """Validated code of a contact type."""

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


class ContactTypeDetailsFields(BaseModel):
    """Validated name and icon of a contact type."""

    name: str = Field(min_length=1, max_length=NAME_MAX_LENGTH)
    icon_name: str | None = Field(default=None, max_length=ICON_NAME_MAX_LENGTH)

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value: object) -> object:
        """Trim the name before validation."""
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("icon_name", mode="before")
    @classmethod
    def normalize_icon_name(cls, value: object) -> object:
        """Trim the icon name and drop empty values."""
        if not isinstance(value, str):
            return value
        normalized = value.strip()
        return normalized or None
