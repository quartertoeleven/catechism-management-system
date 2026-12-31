"""Shared constants for the directory domain."""

from typing import Final

ADDRESS_MAX_LENGTH: Final[int] = 255
CONTACT_VALUE_MAX_LENGTH: Final[int] = 255
AVATAR_MAX_BYTES: Final[int] = 1024 * 1024
AVATAR_JPEG_SIGNATURE: Final[bytes] = b"\xff\xd8\xff"

PATRON_SAINT_DAY_MIN: Final[int] = 1
PATRON_SAINT_DAY_MAX: Final[int] = 31
PATRON_SAINT_MONTH_MIN: Final[int] = 1
PATRON_SAINT_MONTH_MAX: Final[int] = 12
