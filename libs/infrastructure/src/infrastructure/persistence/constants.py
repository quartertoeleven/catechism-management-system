"""Shared constants for the persistence layer."""

from typing import Final

from domain.directory.constants import (
    ADDRESS_MAX_LENGTH,
    CONTACT_VALUE_MAX_LENGTH,
    JOB_MAX_LENGTH,
    PARISH_MAX_LENGTH,
    STUDENT_CODE_MAX_LENGTH,
)
from domain.master_data.constants import (
    CODE_MAX_LENGTH,
    ICON_NAME_MAX_LENGTH,
    NAME_MAX_LENGTH,
)

__all__ = [
    "ADDRESS_MAX_LENGTH",
    "CODE_MAX_LENGTH",
    "COLOR_MAX_LENGTH",
    "CONTACT_VALUE_MAX_LENGTH",
    "DIRECTORY_SCHEMA",
    "GENDER_ENUM_NAME",
    "ICON_NAME_MAX_LENGTH",
    "JOB_MAX_LENGTH",
    "MASTER_DATA_SCHEMA",
    "NAME_MAX_LENGTH",
    "PARISH_MAX_LENGTH",
    "STUDENT_CODE_MAX_LENGTH",
    "STUDY_YEAR_SCHEMA",
]

DIRECTORY_SCHEMA: Final[str] = "directory"
MASTER_DATA_SCHEMA: Final[str] = "master_data"
STUDY_YEAR_SCHEMA: Final[str] = "study_year"

GENDER_ENUM_NAME: Final[str] = "gender"

COLOR_MAX_LENGTH: Final[int] = 7
