"""Shared constants for the directory domain."""

from typing import Final

ADDRESS_MAX_LENGTH: Final[int] = 255
PARISH_MAX_LENGTH: Final[int] = 30
JOB_MAX_LENGTH: Final[int] = 100
CONTACT_VALUE_MAX_LENGTH: Final[int] = 255
AVATAR_MAX_BYTES: Final[int] = 1024 * 1024
AVATAR_JPEG_SIGNATURE: Final[bytes] = b"\xff\xd8\xff"

CATECHIST_CODE_MAX_LENGTH: Final[int] = 20
CATECHIST_CODE_PREFIX: Final[str] = "GLV-"
CATECHIST_CODE_PATTERN: Final[str] = r"^GLV-[A-Z0-9]+$"

STUDENT_CODE_MAX_LENGTH: Final[int] = 50
STUDENT_CODE_MARKER: Final[str] = "HS"
STUDENT_CODE_SEPARATOR: Final[str] = "-"
STUDENT_CODE_SEQUENCE_MIN: Final[int] = 1
STUDENT_CODE_SEQUENCE_WIDTH: Final[int] = 4

PATRON_SAINT_DAY_MIN: Final[int] = 1
PATRON_SAINT_DAY_MAX: Final[int] = 31
PATRON_SAINT_MONTH_MIN: Final[int] = 1
PATRON_SAINT_MONTH_MAX: Final[int] = 12
