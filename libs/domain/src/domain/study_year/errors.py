"""Study year domain errors."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Final

GENERAL_SCHEDULE_PERIOD_MESSAGE: Final[str] = (
    "General schedule end {end_at!s} is before start {start_at!s}."
)
GENERAL_SCHEDULE_NOT_FOUND_MESSAGE: Final[str] = (
    "General schedule {schedule_id!s} does not exist."
)
GRADE_SCHEDULE_PERIOD_MESSAGE: Final[str] = (
    "Grade schedule end {end_at!s} is before start {start_at!s}."
)
GRADE_SCHEDULE_NOT_FOUND_MESSAGE: Final[str] = (
    "Grade schedule {schedule_id!s} does not exist."
)
GRADE_CODE_ALREADY_EXISTS_MESSAGE: Final[str] = "Grade code {code!r} already exists."
GRADE_CODE_EXISTS_AS_SOFT_DELETED_MESSAGE: Final[str] = (
    "Grade code {code!r} already exists as soft-deleted grade {grade_name!r}."
)
GRADE_NOT_FOUND_MESSAGE: Final[str] = "Grade {grade_id!s} does not exist."
GRADE_CODE_TOO_LONG_MESSAGE: Final[str] = (
    "Grade code {code!r} exceeds maximum length {max_length}."
)
GRADE_CATECHIST_NOT_FOUND_MESSAGE: Final[str] = (
    "Catechist {catechist_id!s} does not exist or is inactive."
)
UNIT_CODE_ALREADY_EXISTS_MESSAGE: Final[str] = "Unit code {code!r} already exists."
UNIT_CODE_EXISTS_AS_SOFT_DELETED_MESSAGE: Final[str] = (
    "Unit code {code!r} already exists as soft-deleted unit {unit_name!r}."
)
UNIT_NOT_FOUND_MESSAGE: Final[str] = "Unit {unit_ref!s} does not exist."
UNIT_CODE_TOO_LONG_MESSAGE: Final[str] = (
    "Unit code {code!r} exceeds maximum length {max_length}."
)
UNIT_GRADE_NOT_FOUND_MESSAGE: Final[str] = (
    "Grade {grade_code!r} does not exist in the study year."
)
UNIT_CATECHIST_NOT_FOUND_MESSAGE: Final[str] = (
    "Catechist {catechist_id!s} does not exist or is inactive."
)


class GeneralSchedulePeriodError(Exception):
    """Raised when a general schedule ends before it starts."""

    def __init__(self, *, start_at: datetime, end_at: datetime) -> None:
        super().__init__(
            GENERAL_SCHEDULE_PERIOD_MESSAGE.format(
                start_at=start_at,
                end_at=end_at,
            )
        )
        self.start_at = start_at
        self.end_at = end_at


class GeneralScheduleNotFoundError(Exception):
    """Raised when the requested general schedule does not exist."""

    def __init__(self, schedule_id: uuid.UUID) -> None:
        super().__init__(
            GENERAL_SCHEDULE_NOT_FOUND_MESSAGE.format(schedule_id=schedule_id)
        )
        self.schedule_id = schedule_id


class GradeSchedulePeriodError(Exception):
    """Raised when a grade schedule ends before it starts."""

    def __init__(self, *, start_at: datetime, end_at: datetime) -> None:
        super().__init__(
            GRADE_SCHEDULE_PERIOD_MESSAGE.format(
                start_at=start_at,
                end_at=end_at,
            )
        )
        self.start_at = start_at
        self.end_at = end_at


class GradeScheduleNotFoundError(Exception):
    """Raised when the requested grade schedule does not exist."""

    def __init__(self, schedule_id: uuid.UUID) -> None:
        super().__init__(
            GRADE_SCHEDULE_NOT_FOUND_MESSAGE.format(schedule_id=schedule_id)
        )
        self.schedule_id = schedule_id


class GradeCodeAlreadyExistsError(Exception):
    """Raised when creating a grade with a code already in use."""

    def __init__(self, code: str) -> None:
        super().__init__(GRADE_CODE_ALREADY_EXISTS_MESSAGE.format(code=code))
        self.code = code


class GradeCodeExistsAsSoftDeletedError(Exception):
    """Raised when creating a grade whose code belongs to a soft-deleted grade."""

    def __init__(self, *, code: str, grade_name: str) -> None:
        super().__init__(
            GRADE_CODE_EXISTS_AS_SOFT_DELETED_MESSAGE.format(
                code=code,
                grade_name=grade_name,
            )
        )
        self.code = code
        self.grade_name = grade_name


class GradeNotFoundError(Exception):
    """Raised when the requested grade does not exist."""

    def __init__(self, grade_code: str) -> None:
        super().__init__(GRADE_NOT_FOUND_MESSAGE.format(grade_id=grade_code))
        self.grade_code = grade_code


class GradeCodeTooLongError(Exception):
    """Raised when a composed grade code exceeds the maximum length."""

    def __init__(self, *, code: str, max_length: int) -> None:
        super().__init__(
            GRADE_CODE_TOO_LONG_MESSAGE.format(
                code=code,
                max_length=max_length,
            )
        )
        self.code = code
        self.max_length = max_length


class GradeCatechistNotFoundError(Exception):
    """Raised when an assigned catechist does not exist or is inactive."""

    def __init__(self, catechist_id: uuid.UUID) -> None:
        super().__init__(
            GRADE_CATECHIST_NOT_FOUND_MESSAGE.format(
                catechist_id=catechist_id,
            )
        )
        self.catechist_id = catechist_id


class UnitCodeAlreadyExistsError(Exception):
    """Raised when creating a unit with a code already in use."""

    def __init__(self, code: str) -> None:
        super().__init__(UNIT_CODE_ALREADY_EXISTS_MESSAGE.format(code=code))
        self.code = code


class UnitCodeExistsAsSoftDeletedError(Exception):
    """Raised when creating a unit whose code belongs to a soft-deleted unit."""

    def __init__(self, *, code: str, unit_name: str) -> None:
        super().__init__(
            UNIT_CODE_EXISTS_AS_SOFT_DELETED_MESSAGE.format(
                code=code,
                unit_name=unit_name,
            )
        )
        self.code = code
        self.unit_name = unit_name


class UnitNotFoundError(Exception):
    """Raised when the requested unit does not exist."""

    def __init__(self, unit_ref: uuid.UUID | str) -> None:
        super().__init__(UNIT_NOT_FOUND_MESSAGE.format(unit_ref=unit_ref))
        self.unit_ref = unit_ref


class UnitCodeTooLongError(Exception):
    """Raised when a composed unit code exceeds the maximum length."""

    def __init__(self, *, code: str, max_length: int) -> None:
        super().__init__(
            UNIT_CODE_TOO_LONG_MESSAGE.format(
                code=code,
                max_length=max_length,
            )
        )
        self.code = code
        self.max_length = max_length


class UnitGradeNotFoundError(Exception):
    """Raised when the grade is missing or outside the study year."""

    def __init__(self, grade_code: str) -> None:
        super().__init__(UNIT_GRADE_NOT_FOUND_MESSAGE.format(grade_code=grade_code))
        self.grade_code = grade_code


class UnitCatechistNotFoundError(Exception):
    """Raised when an assigned catechist does not exist or is inactive."""

    def __init__(self, catechist_id: uuid.UUID) -> None:
        super().__init__(
            UNIT_CATECHIST_NOT_FOUND_MESSAGE.format(catechist_id=catechist_id)
        )
        self.catechist_id = catechist_id
