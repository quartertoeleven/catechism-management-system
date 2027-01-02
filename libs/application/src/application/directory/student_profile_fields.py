"""Validated request models for student and parent guardian endpoints."""

from __future__ import annotations

import uuid
from datetime import date
from typing import Final, Self

from domain.directory.constants import (
    ADDRESS_MAX_LENGTH,
    CONTACT_VALUE_MAX_LENGTH,
    JOB_MAX_LENGTH,
    PARISH_MAX_LENGTH,
    PATRON_SAINT_DAY_MAX,
    PATRON_SAINT_DAY_MIN,
    PATRON_SAINT_MONTH_MAX,
    PATRON_SAINT_MONTH_MIN,
)
from domain.directory.enums import Gender
from domain.directory.errors import InvalidPatronSaintDayError
from domain.directory.validation import validate_patron_saint_day
from domain.master_data.constants import NAME_MAX_LENGTH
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
PARENT_GUARDIAN_CHOICE_MESSAGE: Final[str] = (
    "Provide exactly one of parent_guardian_id or new_parent_guardian."
)
FULL_NAME_MIN_WORDS: Final[int] = 2
FULL_NAME_MAX_LENGTH: Final[int] = NAME_MAX_LENGTH * 3 + 2
FULL_NAME_MIN_WORDS_MESSAGE: Final[str] = "full_name must contain at least two words."
FULL_NAME_PART_MAX_MESSAGE: Final[str] = (
    f"Each full_name part must not exceed {NAME_MAX_LENGTH} characters."
)


def split_student_full_name(
    full_name: str,
) -> tuple[str, str | None, str]:
    """Split a combined full name into last, middle, and first names."""
    parts = full_name.split()
    if len(parts) < FULL_NAME_MIN_WORDS:
        raise ValueError(FULL_NAME_MIN_WORDS_MESSAGE)
    last_name = parts[0]
    first_name = parts[-1]
    middle_name = " ".join(parts[1:-1]) or None
    return last_name, middle_name, first_name


def _normalize_optional_text(value: object) -> object:
    if not isinstance(value, str):
        return value
    normalized = value.strip()
    return normalized or None


def _normalize_required_text(value: object) -> object:
    if isinstance(value, str):
        return value.strip()
    return value


class StudentPersonalBaseFields(BaseModel):
    """Personal fields shared by student creation and profile updates."""

    saint_name: str | None = Field(default=None, max_length=NAME_MAX_LENGTH)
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

    @field_validator("saint_name", mode="before")
    @classmethod
    def normalize_optional_name(cls, value: object) -> object:
        """Trim optional names and drop empty values."""
        return _normalize_optional_text(value)

    @model_validator(mode="after")
    def validate_patron_saint(self) -> Self:
        """Require both patron saint fields and a valid calendar day."""
        if (self.patron_saint_day is None) != (self.patron_saint_month is None):
            raise ValueError(PATRON_SAINT_DAY_PAIR_MESSAGE)
        if self.patron_saint_day is not None and self.patron_saint_month is not None:
            try:
                validate_patron_saint_day(
                    self.patron_saint_day,
                    self.patron_saint_month,
                )
            except InvalidPatronSaintDayError as error:
                raise ValueError(PATRON_SAINT_DAY_INVALID_MESSAGE) from error
        return self


class StudentPersonalFields(StudentPersonalBaseFields):
    """Validated personal section of a student."""

    last_name: str = Field(min_length=1, max_length=NAME_MAX_LENGTH)
    middle_name: str | None = Field(default=None, max_length=NAME_MAX_LENGTH)
    first_name: str = Field(min_length=1, max_length=NAME_MAX_LENGTH)

    @field_validator("middle_name", mode="before")
    @classmethod
    def normalize_optional_middle_name(cls, value: object) -> object:
        """Trim optional middle names and drop empty values."""
        return _normalize_optional_text(value)

    @field_validator("last_name", "first_name", mode="before")
    @classmethod
    def normalize_required_name(cls, value: object) -> object:
        """Trim required names before validation."""
        return _normalize_required_text(value)


class StudentParishFields(BaseModel):
    """Validated parish section of a student."""

    parish: str | None = Field(default=None, max_length=PARISH_MAX_LENGTH)
    parish_zone: str | None = Field(default=None, max_length=PARISH_MAX_LENGTH)
    parish_sub_zone: str | None = Field(
        default=None,
        max_length=PARISH_MAX_LENGTH,
    )

    @field_validator("parish", "parish_zone", "parish_sub_zone", mode="before")
    @classmethod
    def normalize_parish_values(cls, value: object) -> object:
        """Trim parish fields and drop empty values."""
        return _normalize_optional_text(value)


class ContactUpdateFields(BaseModel):
    """Validated contact entry supplied in a profile update."""

    id: uuid.UUID | None = None
    contact_type_id: uuid.UUID
    value: str = Field(min_length=1, max_length=CONTACT_VALUE_MAX_LENGTH)
    is_primary: bool = False
    note: str | None = None

    @field_validator("value", mode="before")
    @classmethod
    def normalize_value(cls, value: object) -> object:
        """Trim the contact value before validation."""
        return _normalize_required_text(value)

    @field_validator("note", mode="before")
    @classmethod
    def normalize_note(cls, value: object) -> object:
        """Trim notes and drop empty values."""
        return _normalize_optional_text(value)


class ContactSectionFields(BaseModel):
    """Validated contact section of a student profile update."""

    address1: str | None = Field(default=None, max_length=ADDRESS_MAX_LENGTH)
    address2: str | None = Field(default=None, max_length=ADDRESS_MAX_LENGTH)
    contacts: list[ContactUpdateFields] = Field(default_factory=list)

    @field_validator("address1", "address2", mode="before")
    @classmethod
    def normalize_address(cls, value: object) -> object:
        """Trim addresses and drop empty values."""
        return _normalize_optional_text(value)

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


class UpdateStudentProfileRequest(BaseModel):
    """Payload updating every editable student profile section."""

    personal: StudentPersonalFields
    parish: StudentParishFields
    contact: ContactSectionFields


class ParentGuardianContactFields(BaseModel):
    """Validated contact entry supplied for a parent guardian."""

    id: uuid.UUID | None = None
    contact_type_id: uuid.UUID
    value: str = Field(min_length=1, max_length=CONTACT_VALUE_MAX_LENGTH)
    is_primary: bool = False
    note: str | None = None

    @field_validator("value", mode="before")
    @classmethod
    def normalize_value(cls, value: object) -> object:
        """Trim the contact value before validation."""
        return _normalize_required_text(value)

    @field_validator("note", mode="before")
    @classmethod
    def normalize_note(cls, value: object) -> object:
        """Trim notes and drop empty values."""
        return _normalize_optional_text(value)


class ParentGuardianProfileFields(BaseModel):
    """Validated editable fields of a shared parent guardian."""

    full_name: str = Field(min_length=1, max_length=NAME_MAX_LENGTH)
    saint_name: str | None = Field(default=None, max_length=NAME_MAX_LENGTH)
    job: str | None = Field(default=None, max_length=JOB_MAX_LENGTH)
    note: str | None = None
    contacts: list[ParentGuardianContactFields] = Field(default_factory=list)

    @field_validator("full_name", mode="before")
    @classmethod
    def normalize_full_name(cls, value: object) -> object:
        """Trim the required full name."""
        return _normalize_required_text(value)

    @field_validator("saint_name", "job", "note", mode="before")
    @classmethod
    def normalize_optional_fields(cls, value: object) -> object:
        """Trim optional fields and drop empty values."""
        return _normalize_optional_text(value)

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


class UpdateParentGuardianProfileRequest(ParentGuardianProfileFields):
    """Payload updating a shared parent guardian profile."""


class AddStudentParentGuardianRequest(BaseModel):
    """Payload linking a guardian, either existing or newly created."""

    relation_id: uuid.UUID
    parent_guardian_id: uuid.UUID | None = None
    new_parent_guardian: ParentGuardianProfileFields | None = None

    @model_validator(mode="after")
    def validate_guardian_choice(self) -> Self:
        """Require exactly one of existing id or new guardian payload."""
        has_existing = self.parent_guardian_id is not None
        has_new = self.new_parent_guardian is not None
        if has_existing == has_new:
            raise ValueError(PARENT_GUARDIAN_CHOICE_MESSAGE)
        return self


class UpdateStudentParentGuardianRequest(BaseModel):
    """Payload changing the relation of an existing student guardian link."""

    relation_id: uuid.UUID


class CreateStudentRequest(StudentPersonalBaseFields):
    """Payload creating a student with an auto-generated code."""

    study_year_code: str | None = Field(default=None, min_length=1, max_length=20)
    full_name: str = Field(min_length=1, max_length=FULL_NAME_MAX_LENGTH)

    @field_validator("study_year_code", mode="before")
    @classmethod
    def normalize_study_year_code(cls, value: object) -> object:
        """Trim the study year code and drop empty values."""
        return _normalize_optional_text(value)

    @field_validator("full_name", mode="before")
    @classmethod
    def normalize_full_name(cls, value: object) -> object:
        """Collapse whitespace in the combined full name."""
        if not isinstance(value, str):
            return value
        return " ".join(value.split())

    @model_validator(mode="after")
    def validate_full_name_parts(self) -> Self:
        """Split the combined full name and enforce part length limits."""
        parts = split_student_full_name(self.full_name)
        if any(part is not None and len(part) > NAME_MAX_LENGTH for part in parts):
            raise ValueError(FULL_NAME_PART_MAX_MESSAGE)
        return self
