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
INVALID_CONTACT_OWNER_MESSAGE: Final[str] = (
    "A contact must belong to exactly one catechist, student, or parent guardian."
)
STUDENT_NOT_FOUND_MESSAGE: Final[str] = "Student {student_id!s} does not exist."
STUDENT_CONTACT_NOT_FOUND_MESSAGE: Final[str] = (
    "Contact {contact_id!s} does not belong to this student."
)
PARENT_GUARDIAN_NOT_FOUND_MESSAGE: Final[str] = (
    "Parent guardian {parent_guardian_id!s} does not exist."
)
PARENT_GUARDIAN_CONTACT_NOT_FOUND_MESSAGE: Final[str] = (
    "Contact {contact_id!s} does not belong to this parent guardian."
)
STUDENT_PARENT_GUARDIAN_LINK_NOT_FOUND_MESSAGE: Final[str] = (
    "Parent guardian link {link_id!s} does not belong to this student."
)
DUPLICATE_CONTACT_MESSAGE: Final[str] = "Contact {contact_id!s} appears more than once."
DUPLICATE_PARENT_GUARDIAN_LINK_MESSAGE: Final[str] = (
    "Parent guardian {parent_guardian_id!s} is linked more than once."
)
INVALID_STUDENT_CODE_MESSAGE: Final[str] = (
    "Student code {code!r} is invalid for study year {study_year_code!r} "
    "and sequence {sequence!r}."
)
INVALID_CATECHIST_CODE_MESSAGE: Final[str] = (
    "Catechist code {code!r} must start with 'GLV-' followed by uppercase "
    "letters or digits."
)
CATECHIST_CODE_ALREADY_EXISTS_MESSAGE: Final[str] = (
    "Catechist code {code!r} already exists."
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


class InvalidContactOwnerError(Exception):
    """Raised when a contact does not have exactly one owner."""

    def __init__(self) -> None:
        super().__init__(INVALID_CONTACT_OWNER_MESSAGE)


class StudentNotFoundError(Exception):
    """Raised when the requested student does not exist."""

    def __init__(self, student_id: uuid.UUID | str) -> None:
        super().__init__(STUDENT_NOT_FOUND_MESSAGE.format(student_id=student_id))
        self.student_id = student_id


class StudentContactNotFoundError(Exception):
    """Raised when an updated contact does not belong to the student."""

    def __init__(self, contact_id: uuid.UUID) -> None:
        super().__init__(
            STUDENT_CONTACT_NOT_FOUND_MESSAGE.format(contact_id=contact_id)
        )
        self.contact_id = contact_id


class ParentGuardianNotFoundError(Exception):
    """Raised when the requested parent guardian does not exist."""

    def __init__(self, parent_guardian_id: uuid.UUID | str) -> None:
        super().__init__(
            PARENT_GUARDIAN_NOT_FOUND_MESSAGE.format(
                parent_guardian_id=parent_guardian_id
            )
        )
        self.parent_guardian_id = parent_guardian_id


class ParentGuardianContactNotFoundError(Exception):
    """Raised when an updated contact does not belong to the parent guardian."""

    def __init__(self, contact_id: uuid.UUID) -> None:
        super().__init__(
            PARENT_GUARDIAN_CONTACT_NOT_FOUND_MESSAGE.format(contact_id=contact_id)
        )
        self.contact_id = contact_id


class StudentParentGuardianLinkNotFoundError(Exception):
    """Raised when a link does not belong to the student."""

    def __init__(self, link_id: uuid.UUID) -> None:
        super().__init__(
            STUDENT_PARENT_GUARDIAN_LINK_NOT_FOUND_MESSAGE.format(link_id=link_id)
        )
        self.link_id = link_id


class DuplicateContactError(Exception):
    """Raised when the same contact id appears twice in a contact tuple."""

    def __init__(self, contact_id: uuid.UUID) -> None:
        super().__init__(DUPLICATE_CONTACT_MESSAGE.format(contact_id=contact_id))
        self.contact_id = contact_id


class DuplicateParentGuardianLinkError(Exception):
    """Raised when the same parent guardian is linked twice to a student."""

    def __init__(self, parent_guardian_id: uuid.UUID) -> None:
        super().__init__(
            DUPLICATE_PARENT_GUARDIAN_LINK_MESSAGE.format(
                parent_guardian_id=parent_guardian_id
            )
        )
        self.parent_guardian_id = parent_guardian_id


class InvalidCatechistCodeError(Exception):
    """Raised when a catechist code does not match the required format."""

    def __init__(self, code: str) -> None:
        super().__init__(INVALID_CATECHIST_CODE_MESSAGE.format(code=code))
        self.code = code


class CatechistCodeAlreadyExistsError(Exception):
    """Raised when a catechist code is already used."""

    def __init__(self, code: str) -> None:
        super().__init__(CATECHIST_CODE_ALREADY_EXISTS_MESSAGE.format(code=code))
        self.code = code


class InvalidStudentCodeError(Exception):
    """Raised when a student code cannot be generated from its inputs."""

    def __init__(
        self,
        *,
        code: str,
        study_year_code: str,
        sequence: int,
    ) -> None:
        super().__init__(
            INVALID_STUDENT_CODE_MESSAGE.format(
                code=code,
                study_year_code=study_year_code,
                sequence=sequence,
            )
        )
        self.code = code
        self.study_year_code = study_year_code
        self.sequence = sequence
