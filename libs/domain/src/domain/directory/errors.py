"""Directory domain errors."""

from __future__ import annotations

import uuid
from typing import Final

CATECHIST_NOT_FOUND_MESSAGE: Final[str] = "Catechist {catechist_id!s} does not exist."
CATECHIST_INACTIVE_MESSAGE: Final[str] = "Catechist {catechist_id!s} is inactive."
INVALID_PATRON_SAINT_DAY_MESSAGE: Final[str] = (
    "Patron saint day {day!r}/{month!r} is not a valid day/month pair."
)
INVALID_CONTACT_PRIMARY_MESSAGE: Final[str] = (
    "A contact list with entries must have exactly one primary contact."
)
DUPLICATE_CATECHIST_CONTACT_MESSAGE: Final[str] = (
    "Contact {contact_id!s} appears more than once."
)
CATECHIST_CONTACT_NOT_FOUND_MESSAGE: Final[str] = (
    "Contact {contact_id!s} does not belong to this catechist."
)
CONTACT_TYPE_UNAVAILABLE_MESSAGE: Final[str] = (
    "Contact type {contact_type_id!s} does not exist or is inactive."
)
CATECHIST_AVATAR_NOT_FOUND_MESSAGE: Final[str] = (
    "Catechist {catechist_code!s} does not have an avatar."
)
INVALID_AVATAR_IMAGE_MESSAGE: Final[str] = "Avatar image must be a valid JPEG."
AVATAR_TOO_LARGE_MESSAGE: Final[str] = (
    "Avatar image must not exceed {max_bytes!s} bytes."
)


class CatechistNotFoundError(Exception):
    """Raised when the requested catechist does not exist."""

    def __init__(self, catechist_id: uuid.UUID | str) -> None:
        super().__init__(CATECHIST_NOT_FOUND_MESSAGE.format(catechist_id=catechist_id))
        self.catechist_id = catechist_id


class CatechistInactiveError(Exception):
    """Raised when an inactive catechist is used in an assignment."""

    def __init__(self, catechist_id: uuid.UUID) -> None:
        super().__init__(CATECHIST_INACTIVE_MESSAGE.format(catechist_id=catechist_id))
        self.catechist_id = catechist_id


class InvalidPatronSaintDayError(Exception):
    """Raised when a patron saint day/month pair is not a valid calendar day."""

    def __init__(self, *, day: int | None, month: int | None) -> None:
        super().__init__(INVALID_PATRON_SAINT_DAY_MESSAGE.format(day=day, month=month))
        self.day = day
        self.month = month


class InvalidContactPrimaryError(Exception):
    """Raised when a non-empty contact list does not have exactly one primary."""

    def __init__(self) -> None:
        super().__init__(INVALID_CONTACT_PRIMARY_MESSAGE)


class DuplicateCatechistContactError(Exception):
    """Raised when the same contact id appears twice in a profile update."""

    def __init__(self, contact_id: uuid.UUID) -> None:
        super().__init__(
            DUPLICATE_CATECHIST_CONTACT_MESSAGE.format(contact_id=contact_id)
        )
        self.contact_id = contact_id


class CatechistContactNotFoundError(Exception):
    """Raised when an updated contact does not belong to the catechist."""

    def __init__(self, contact_id: uuid.UUID) -> None:
        super().__init__(
            CATECHIST_CONTACT_NOT_FOUND_MESSAGE.format(contact_id=contact_id)
        )
        self.contact_id = contact_id


class ContactTypeUnavailableError(Exception):
    """Raised when a contact references a missing or inactive contact type."""

    def __init__(self, contact_type_id: uuid.UUID) -> None:
        super().__init__(
            CONTACT_TYPE_UNAVAILABLE_MESSAGE.format(contact_type_id=contact_type_id)
        )
        self.contact_type_id = contact_type_id


class CatechistAvatarNotFoundError(Exception):
    """Raised when a catechist exists but has no stored avatar."""

    def __init__(self, catechist_code: str) -> None:
        super().__init__(
            CATECHIST_AVATAR_NOT_FOUND_MESSAGE.format(catechist_code=catechist_code)
        )
        self.catechist_code = catechist_code


class InvalidAvatarImageError(Exception):
    """Raised when avatar data is not a valid JPEG image."""

    def __init__(self) -> None:
        super().__init__(INVALID_AVATAR_IMAGE_MESSAGE)


class AvatarTooLargeError(Exception):
    """Raised when avatar data exceeds the allowed size."""

    def __init__(self, max_bytes: int) -> None:
        super().__init__(AVATAR_TOO_LARGE_MESSAGE.format(max_bytes=max_bytes))
        self.max_bytes = max_bytes
