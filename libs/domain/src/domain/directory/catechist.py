"""Catechist domain entity."""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, replace
from datetime import date, datetime
from typing import Self

from domain.base_entity import BaseEntity, resolve_actor_code, resolve_timestamp
from domain.directory.constants import (
    AVATAR_JPEG_SIGNATURE,
    AVATAR_MAX_BYTES,
    CATECHIST_CODE_MAX_LENGTH,
    CATECHIST_CODE_PATTERN,
    PATRON_SAINT_DAY_MAX,
    PATRON_SAINT_DAY_MIN,
    PATRON_SAINT_MONTH_MAX,
    PATRON_SAINT_MONTH_MIN,
)
from domain.directory.contact import Contact
from domain.directory.enums import Gender
from domain.directory.errors import (
    AvatarTooLargeError,
    DuplicateCatechistContactError,
    InvalidAvatarImageError,
    InvalidCatechistCodeError,
    InvalidContactPrimaryError,
    InvalidPatronSaintDayError,
)

DAYS_IN_MONTH: tuple[int, ...] = (31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def validate_catechist_code(code: str) -> None:
    """Ensure a catechist code uses the required prefix and format."""
    if len(code) > CATECHIST_CODE_MAX_LENGTH or not re.fullmatch(
        CATECHIST_CODE_PATTERN,
        code,
    ):
        raise InvalidCatechistCodeError(code)


def is_valid_patron_saint_day(day: int, month: int) -> bool:
    """Return whether a day/month pair is a valid calendar day without a year."""
    if not (
        PATRON_SAINT_DAY_MIN <= day <= PATRON_SAINT_DAY_MAX
        and PATRON_SAINT_MONTH_MIN <= month <= PATRON_SAINT_MONTH_MAX
    ):
        return False
    return day <= DAYS_IN_MONTH[month - 1]


@dataclass(frozen=True, slots=True, kw_only=True)
class Catechist(BaseEntity):
    """Person who teaches catechism."""

    code: str
    saint_name: str | None
    first_name: str
    middle_name: str | None
    last_name: str
    gender: Gender
    title_id: uuid.UUID
    title_code: str | None = None
    title_name: str | None = None
    date_of_birth: date | None = None
    patron_saint_day: int | None = None
    patron_saint_month: int | None = None
    address1: str | None = None
    address2: str | None = None
    baptism_date: date | None = None
    confirmation_date: date | None = None
    catechism_graduation_date: date | None = None
    catechist_promise_date: date | None = None
    avatar_data: bytes | None = None
    has_avatar: bool = False
    contacts: tuple[Contact, ...] = ()

    @property
    def full_name(self) -> str:
        """Return the display name ordered last, middle, first."""
        parts = (self.last_name, self.middle_name, self.first_name)
        return " ".join(part.strip() for part in parts if part and part.strip())

    def update_profile(
        self,
        *,
        title_id: uuid.UUID,
        title_code: str,
        title_name: str,
        saint_name: str | None,
        first_name: str,
        middle_name: str | None,
        last_name: str,
        gender: Gender,
        date_of_birth: date | None,
        patron_saint_day: int | None,
        patron_saint_month: int | None,
        address1: str | None,
        address2: str | None,
        baptism_date: date | None,
        confirmation_date: date | None,
        catechism_graduation_date: date | None,
        catechist_promise_date: date | None,
        contacts: tuple[Contact, ...],
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity with updated profile sections and audit metadata."""
        validate_patron_saint_day(patron_saint_day, patron_saint_month)
        _validate_contacts(contacts)
        return replace(
            self,
            title_id=title_id,
            title_code=title_code,
            title_name=title_name,
            saint_name=saint_name,
            first_name=first_name,
            middle_name=middle_name,
            last_name=last_name,
            gender=gender,
            date_of_birth=date_of_birth,
            patron_saint_day=patron_saint_day,
            patron_saint_month=patron_saint_month,
            address1=address1,
            address2=address2,
            baptism_date=baptism_date,
            confirmation_date=confirmation_date,
            catechism_graduation_date=catechism_graduation_date,
            catechist_promise_date=catechist_promise_date,
            contacts=contacts,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )

    def update_avatar(
        self,
        *,
        avatar_data: bytes,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity with a validated JPEG avatar."""
        _validate_avatar(avatar_data)
        return replace(
            self,
            avatar_data=avatar_data,
            has_avatar=True,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )

    def clear_avatar(
        self,
        *,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity without an avatar."""
        return replace(
            self,
            avatar_data=None,
            has_avatar=False,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )


def _validate_avatar(avatar_data: bytes) -> None:
    if len(avatar_data) > AVATAR_MAX_BYTES:
        raise AvatarTooLargeError(AVATAR_MAX_BYTES)
    if not avatar_data.startswith(AVATAR_JPEG_SIGNATURE):
        raise InvalidAvatarImageError()


def validate_patron_saint_day(day: int | None, month: int | None) -> None:
    if day is None and month is None:
        return
    if day is None or month is None:
        raise InvalidPatronSaintDayError(day=day, month=month)
    if not is_valid_patron_saint_day(day, month):
        raise InvalidPatronSaintDayError(day=day, month=month)


def _validate_contacts(contacts: tuple[Contact, ...]) -> None:
    seen_ids: set[uuid.UUID] = set()
    for contact in contacts:
        if contact.id in seen_ids:
            raise DuplicateCatechistContactError(contact.id)
        seen_ids.add(contact.id)

    primary_count = sum(1 for contact in contacts if contact.is_primary)
    if contacts and primary_count != 1:
        raise InvalidContactPrimaryError()
