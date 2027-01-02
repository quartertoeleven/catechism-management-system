"""Request model for creating a catechist."""

from domain.directory.constants import (
    CATECHIST_CODE_MAX_LENGTH,
    CATECHIST_CODE_PATTERN,
)
from pydantic import Field, field_validator

from application.directory.catechist_profile_fields import (
    CatechistPersonalUpdateFields,
)


class CreateCatechistRequest(CatechistPersonalUpdateFields):
    """Payload creating a catechist from personal information."""

    code: str = Field(
        min_length=1,
        max_length=CATECHIST_CODE_MAX_LENGTH,
        pattern=CATECHIST_CODE_PATTERN,
    )

    @field_validator("code", mode="before")
    @classmethod
    def normalize_code(cls, value: object) -> object:
        """Trim and uppercase the catechist code before validation."""
        if isinstance(value, str):
            return value.strip().upper()
        return value
