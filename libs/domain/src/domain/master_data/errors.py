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
