"""Business rules for study year entities."""

from typing import Final

GENERAL_SCHEDULE_NAME_MAX_LENGTH: Final[int] = 100
GRADE_SCHEDULE_NAME_MAX_LENGTH: Final[int] = 100
GRADE_CODE_MAX_LENGTH: Final[int] = 20
GRADE_NAME_MAX_LENGTH: Final[int] = 50
GRADE_CODE_PATTERN: Final[str] = r"^[A-Z0-9_]+$"
GRADE_CODE_SEPARATOR: Final[str] = "-"
UNIT_CODE_MAX_LENGTH: Final[int] = 50
UNIT_CODE_PATTERN: Final[str] = GRADE_CODE_PATTERN
UNIT_NAME_MAX_LENGTH: Final[int] = 50
UNIT_CODE_SEPARATOR: Final[str] = "-"
