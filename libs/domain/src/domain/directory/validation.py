"""Shared validation helpers for the directory domain."""

from __future__ import annotations

from domain.directory.constants import (
    PATRON_SAINT_DAY_MAX,
    PATRON_SAINT_DAY_MIN,
    PATRON_SAINT_MONTH_MAX,
    PATRON_SAINT_MONTH_MIN,
)
from domain.directory.contact import Contact
from domain.directory.errors import (
    DuplicateContactError,
    InvalidContactPrimaryError,
    InvalidPatronSaintDayError,
)

DAYS_IN_MONTH: tuple[int, ...] = (31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def is_valid_patron_saint_day(day: int, month: int) -> bool:
    """Return whether a day/month pair is a valid calendar day without a year."""
    if not (
        PATRON_SAINT_DAY_MIN <= day <= PATRON_SAINT_DAY_MAX
        and PATRON_SAINT_MONTH_MIN <= month <= PATRON_SAINT_MONTH_MAX
    ):
        return False
    return day <= DAYS_IN_MONTH[month - 1]


def validate_patron_saint_day(day: int | None, month: int | None) -> None:
    """Raise when a patron saint day/month pair is incomplete or invalid."""
    if day is None and month is None:
        return
    if day is None or month is None:
        raise InvalidPatronSaintDayError(day=day, month=month)
    if not is_valid_patron_saint_day(day, month):
        raise InvalidPatronSaintDayError(day=day, month=month)


def validate_contacts(contacts: tuple[Contact, ...]) -> None:
    """Raise when contacts contain duplicates or lack exactly one primary."""
    seen_ids: set[object] = set()
    for contact in contacts:
        if contact.id in seen_ids:
            raise DuplicateContactError(contact.id)
        seen_ids.add(contact.id)

    primary_count = sum(1 for contact in contacts if contact.is_primary)
    if contacts and primary_count != 1:
        raise InvalidContactPrimaryError()
