"""Master data domain errors."""

from __future__ import annotations

import uuid
from typing import Final

CODE_ALREADY_EXISTS_MESSAGE: Final[str] = (
    "Schedule activity type code {code!r} already exists."
)
NOT_FOUND_MESSAGE: Final[str] = (
    "Schedule activity type {activity_type_id!s} does not exist."
)
SYSTEM_TYPE_MESSAGE: Final[str] = (
    "Schedule activity type {activity_type_id!s} is a system type "
    "and cannot be deleted."
)


class ScheduleActivityTypeCodeAlreadyExistsError(Exception):
    """Raised when creating an activity type with a code already in use."""

    def __init__(self, code: str) -> None:
        super().__init__(CODE_ALREADY_EXISTS_MESSAGE.format(code=code))
        self.code = code


class ScheduleActivityTypeNotFoundError(Exception):
    """Raised when the requested activity type does not exist."""

    def __init__(self, activity_type_id: uuid.UUID) -> None:
        super().__init__(NOT_FOUND_MESSAGE.format(activity_type_id=activity_type_id))
        self.activity_type_id = activity_type_id


class ScheduleActivityTypeSystemError(Exception):
    """Raised when deleting a system activity type is attempted."""

    def __init__(self, activity_type_id: uuid.UUID) -> None:
        super().__init__(SYSTEM_TYPE_MESSAGE.format(activity_type_id=activity_type_id))
        self.activity_type_id = activity_type_id
