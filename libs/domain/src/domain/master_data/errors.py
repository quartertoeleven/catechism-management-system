"""Master data domain errors."""

from __future__ import annotations

import uuid
from typing import Final

CODE_ALREADY_EXISTS_MESSAGE: Final[str] = (
    "Schedule activity type code {code!r} already exists."
)
CODE_EXISTS_AS_SOFT_DELETED_MESSAGE: Final[str] = (
    "Schedule activity type code {code!r} already exists as soft-deleted "
    "activity type {activity_type_name!r}."
)
NOT_FOUND_MESSAGE: Final[str] = (
    "Schedule activity type {activity_type_id!s} does not exist."
)
SYSTEM_TYPE_MESSAGE: Final[str] = (
    "Schedule activity type {activity_type_id!s} is a system type "
    "and cannot be deleted."
)
CONTACT_TYPE_CODE_ALREADY_EXISTS_MESSAGE: Final[str] = (
    "Contact type code {code!r} already exists."
)
CONTACT_TYPE_CODE_EXISTS_AS_SOFT_DELETED_MESSAGE: Final[str] = (
    "Contact type code {code!r} already exists as soft-deleted "
    "contact type {contact_type_name!r}."
)
CONTACT_TYPE_NOT_FOUND_MESSAGE: Final[str] = (
    "Contact type {contact_type_id!s} does not exist."
)
CONTACT_TYPE_SYSTEM_MESSAGE: Final[str] = (
    "Contact type {contact_type_id!s} is a system type and cannot be deleted."
)
CATECHIST_TITLE_NOT_FOUND_MESSAGE: Final[str] = (
    "Catechist title {title_code!r} does not exist or is inactive."
)
STUDY_YEAR_CODE_ALREADY_EXISTS_MESSAGE: Final[str] = (
    "Study year code {code!r} already exists."
)
STUDY_YEAR_CODE_EXISTS_AS_SOFT_DELETED_MESSAGE: Final[str] = (
    "Study year code {code!r} already exists as soft-deleted study year "
    "{study_year_name!r}."
)
STUDY_YEAR_NOT_FOUND_MESSAGE: Final[str] = (
    "Study year {study_year_id!s} does not exist."
)
STUDY_YEAR_READONLY_MESSAGE: Final[str] = (
    "Study year {study_year_id!s} is read-only and cannot be modified."
)
STUDY_YEAR_CURRENT_MESSAGE: Final[str] = (
    "Study year {study_year_id!s} is the current study year and cannot be deleted."
)
STUDY_YEAR_CURRENT_LOCK_MESSAGE: Final[str] = (
    "Study year {study_year_id!s} is the current study year and cannot be locked."
)
PARENT_GUARDIAN_RELATION_NOT_FOUND_MESSAGE: Final[str] = (
    "Parent guardian relation {relation_id!s} does not exist."
)


class ScheduleActivityTypeCodeAlreadyExistsError(Exception):
    """Raised when creating an activity type with a code already in use."""

    def __init__(self, code: str) -> None:
        super().__init__(CODE_ALREADY_EXISTS_MESSAGE.format(code=code))
        self.code = code


class ScheduleActivityTypeCodeExistsAsSoftDeletedError(Exception):
    """Raised when creating an activity type whose code belongs to a deleted one."""

    def __init__(self, *, code: str, activity_type_name: str) -> None:
        super().__init__(
            CODE_EXISTS_AS_SOFT_DELETED_MESSAGE.format(
                code=code,
                activity_type_name=activity_type_name,
            )
        )
        self.code = code
        self.activity_type_name = activity_type_name


class ScheduleActivityTypeNotFoundError(Exception):
    """Raised when the requested activity type does not exist."""

    def __init__(self, activity_type_id: uuid.UUID | str) -> None:
        super().__init__(NOT_FOUND_MESSAGE.format(activity_type_id=activity_type_id))
        self.activity_type_id = activity_type_id


class ScheduleActivityTypeSystemError(Exception):
    """Raised when deleting a system activity type is attempted."""

    def __init__(self, activity_type_id: uuid.UUID | str) -> None:
        super().__init__(SYSTEM_TYPE_MESSAGE.format(activity_type_id=activity_type_id))
        self.activity_type_id = activity_type_id


class ContactTypeCodeAlreadyExistsError(Exception):
    """Raised when creating a contact type with a code already in use."""

    def __init__(self, code: str) -> None:
        super().__init__(CONTACT_TYPE_CODE_ALREADY_EXISTS_MESSAGE.format(code=code))
        self.code = code


class ContactTypeCodeExistsAsSoftDeletedError(Exception):
    """Raised when creating a contact type whose code belongs to a deleted one."""

    def __init__(self, *, code: str, contact_type_name: str) -> None:
        super().__init__(
            CONTACT_TYPE_CODE_EXISTS_AS_SOFT_DELETED_MESSAGE.format(
                code=code,
                contact_type_name=contact_type_name,
            )
        )
        self.code = code
        self.contact_type_name = contact_type_name


class ContactTypeNotFoundError(Exception):
    """Raised when the requested contact type does not exist."""

    def __init__(self, contact_type_id: uuid.UUID | str) -> None:
        super().__init__(
            CONTACT_TYPE_NOT_FOUND_MESSAGE.format(contact_type_id=contact_type_id)
        )
        self.contact_type_id = contact_type_id


class ContactTypeSystemError(Exception):
    """Raised when deleting a system contact type is attempted."""

    def __init__(self, contact_type_id: uuid.UUID | str) -> None:
        super().__init__(
            CONTACT_TYPE_SYSTEM_MESSAGE.format(contact_type_id=contact_type_id)
        )
        self.contact_type_id = contact_type_id


class CatechistTitleNotFoundError(Exception):
    """Raised when a referenced catechist title does not exist."""

    def __init__(self, title_code: str) -> None:
        super().__init__(
            CATECHIST_TITLE_NOT_FOUND_MESSAGE.format(title_code=title_code)
        )
        self.title_code = title_code


class StudyYearCodeAlreadyExistsError(Exception):
    """Raised when creating a study year with a code already in use."""

    def __init__(self, code: str) -> None:
        super().__init__(STUDY_YEAR_CODE_ALREADY_EXISTS_MESSAGE.format(code=code))
        self.code = code


class StudyYearCodeExistsAsSoftDeletedError(Exception):
    """Raised when creating a study year whose code belongs to a deleted year."""

    def __init__(self, *, code: str, study_year_name: str) -> None:
        super().__init__(
            STUDY_YEAR_CODE_EXISTS_AS_SOFT_DELETED_MESSAGE.format(
                code=code,
                study_year_name=study_year_name,
            )
        )
        self.code = code
        self.study_year_name = study_year_name


class StudyYearNotFoundError(Exception):
    """Raised when the requested study year does not exist."""

    def __init__(self, study_year_id: uuid.UUID | str) -> None:
        super().__init__(
            STUDY_YEAR_NOT_FOUND_MESSAGE.format(study_year_id=study_year_id)
        )
        self.study_year_id = study_year_id


class StudyYearReadonlyError(Exception):
    """Raised when modifying a read-only study year is attempted."""

    def __init__(self, study_year_id: uuid.UUID) -> None:
        super().__init__(
            STUDY_YEAR_READONLY_MESSAGE.format(study_year_id=study_year_id)
        )
        self.study_year_id = study_year_id


class StudyYearCurrentError(Exception):
    """Raised when deleting the current study year is attempted."""

    def __init__(self, study_year_id: uuid.UUID) -> None:
        super().__init__(STUDY_YEAR_CURRENT_MESSAGE.format(study_year_id=study_year_id))
        self.study_year_id = study_year_id


class StudyYearCurrentLockError(Exception):
    """Raised when locking the current study year is attempted."""

    def __init__(self, study_year_id: uuid.UUID) -> None:
        super().__init__(
            STUDY_YEAR_CURRENT_LOCK_MESSAGE.format(study_year_id=study_year_id)
        )
        self.study_year_id = study_year_id


class ParentGuardianRelationNotFoundError(Exception):
    """Raised when the requested parent guardian relation does not exist."""

    def __init__(self, relation_id: uuid.UUID | str) -> None:
        super().__init__(
            PARENT_GUARDIAN_RELATION_NOT_FOUND_MESSAGE.format(relation_id=relation_id)
        )
        self.relation_id = relation_id
