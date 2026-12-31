"""Validated request models for the catechist profile endpoint."""

import uuid
from datetime import date
from typing import Final, Self

from domain.directory.catechist import is_valid_patron_saint_day
from domain.directory.constants import (
    ADDRESS_MAX_LENGTH,
    CONTACT_VALUE_MAX_LENGTH,
    PATRON_SAINT_DAY_MAX,
    PATRON_SAINT_DAY_MIN,
    PATRON_SAINT_MONTH_MAX,
    PATRON_SAINT_MONTH_MIN,
)
from domain.directory.enums import Gender
from domain.master_data.constants import (
    CODE_MAX_LENGTH,
    CODE_PATTERN,
    NAME_MAX_LENGTH,
)
from pydantic import BaseModel, Field, field_validator, model_validator

PATRON_SAINT_DAY_PAIR_MESSAGE: Final[str] = (
    "patron_saint_day and patron_saint_month must be provided together."
)
PATRON_SAINT_DAY_INVALID_MESSAGE: Final[str] = (
    "patron_saint_day and patron_saint_month do not form a valid calendar day."
)
CONTACT_PRIMARY_MESSAGE: Final[str] = (
    "A contact list with entries must have exactly one primary contact."
)
DUPLICATE_CONTACT_MESSAGE: Final[str] = "Contact ids must be unique."


class CatechistPersonalUpdateFields(BaseModel):
    """Validated personal section of a catechist profile update."""

    title_code: str = Field(
        min_length=1,
        max_length=CODE_MAX_LENGTH,
        pattern=CODE_PATTERN,
    )
    saint_name: str | None = Field(default=None, max_length=NAME_MAX_LENGTH)
    last_name: str = Field(min_length=1, max_length=NAME_MAX_LENGTH)
    middle_name: str | None = Field(default=None, max_length=NAME_MAX_LENGTH)
    first_name: str = Field(min_length=1, max_length=NAME_MAX_LENGTH)
    gender: Gender
    date_of_birth: date | None = None
    patron_saint_day: int | None = Field(
        default=None,
        ge=PATRON_SAINT_DAY_MIN,
        le=PATRON_SAINT_DAY_MAX,
    )
    patron_saint_month: int | None = Field(
        default=None,
        ge=PATRON_SAINT_MONTH_MIN,
        le=PATRON_SAINT_MONTH_MAX,
    )

    @field_validator("title_code", mode="before")
    @classmethod
    def normalize_title_code(cls, value: object) -> object:
        """Trim and uppercase the title code before validation."""
        if isinstance(value, str):
            return value.strip().upper()
        return value

    @field_validator("saint_name", "middle_name", mode="before")
    @classmethod
    def normalize_optional_name(cls, value: object) -> object:
        """Trim optional names and drop empty values."""
        if not isinstance(value, str):
            return value
        normalized = value.strip()
        return normalized or None

    @field_validator("last_name", "first_name", mode="before")
    @classmethod
    def normalize_required_name(cls, value: object) -> object:
        """Trim required names before validation."""
        if isinstance(value, str):
            return value.strip()
        return value

    @model_validator(mode="after")
    def validate_patron_saint_day(self) -> Self:
        """Require both patron saint day fields and a valid calendar day."""
        day = self.patron_saint_day
        month = self.patron_saint_month
        if (day is None) != (month is None):
            raise ValueError(PATRON_SAINT_DAY_PAIR_MESSAGE)
        if (
            day is not None
            and month is not None
            and not is_valid_patron_saint_day(day, month)
        ):
            raise ValueError(PATRON_SAINT_DAY_INVALID_MESSAGE)
        return self


class CatechistContactFields(BaseModel):
    """Validated contact entry in a catechist profile update."""

    id: uuid.UUID | None = None
    contact_type_id: uuid.UUID
    value: str = Field(min_length=1, max_length=CONTACT_VALUE_MAX_LENGTH)
    is_primary: bool = False

    @field_validator("value", mode="before")
    @classmethod
    def normalize_value(cls, value: object) -> object:
        """Trim the contact value before validation."""
        if isinstance(value, str):
            return value.strip()
        return value


class CatechistContactUpdateFields(BaseModel):
    """Validated contact section of a catechist profile update."""

    address1: str | None = Field(default=None, max_length=ADDRESS_MAX_LENGTH)
    address2: str | None = Field(default=None, max_length=ADDRESS_MAX_LENGTH)
    contacts: list[CatechistContactFields] = Field(default_factory=list)

    @field_validator("address1", "address2", mode="before")
    @classmethod
    def normalize_address(cls, value: object) -> object:
        """Trim addresses and drop empty values."""
        if not isinstance(value, str):
            return value
        normalized = value.strip()
        return normalized or None

    @model_validator(mode="after")
    def validate_contacts(self) -> Self:
        """Require unique ids and exactly one primary among entries."""
        ids = [contact.id for contact in self.contacts if contact.id is not None]
        if len(ids) != len(set(ids)):
            raise ValueError(DUPLICATE_CONTACT_MESSAGE)
        primary_count = sum(1 for contact in self.contacts if contact.is_primary)
        if self.contacts and primary_count != 1:
            raise ValueError(CONTACT_PRIMARY_MESSAGE)
        return self


class CatechistSacramentUpdateFields(BaseModel):
    """Validated sacrament section of a catechist profile update."""

    baptism_date: date | None = None
    confirmation_date: date | None = None
    catechism_graduation_date: date | None = None
    catechist_promise_date: date | None = None


class UpdateCatechistProfileRequest(BaseModel):
    """Payload updating every editable catechist profile section."""

    personal: CatechistPersonalUpdateFields
    contact: CatechistContactUpdateFields
    sacraments: CatechistSacramentUpdateFields
