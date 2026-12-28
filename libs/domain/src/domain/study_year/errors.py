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
GRADE_NOT_FOUND_MESSAGE: Final[str] = "Grade {grade_id!s} does not exist."
GRADE_CODE_TOO_LONG_MESSAGE: Final[str] = (
    "Grade code {code!r} exceeds maximum length {max_length}."
)
GRADE_CATECHIST_NOT_FOUND_MESSAGE: Final[str] = (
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
