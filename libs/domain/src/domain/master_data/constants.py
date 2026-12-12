"""Business rules for schedule activity types."""

from typing import Final

CODE_MAX_LENGTH: Final[int] = 20
NAME_MAX_LENGTH: Final[int] = 50
COLOR_HEX_LENGTH: Final[int] = 6

CODE_PATTERN: Final[str] = r"^[A-Z0-9_]+$"
COLOR_HEX_PATTERN: Final[str] = r"^[0-9a-f]{6}$"
