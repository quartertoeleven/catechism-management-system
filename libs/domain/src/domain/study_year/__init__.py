"""Study year domain: entities owned by a study year."""

from domain.study_year.constants import GENERAL_SCHEDULE_NAME_MAX_LENGTH
from domain.study_year.errors import (
    GeneralScheduleNotFoundError,
    GeneralSchedulePeriodError,
)
from domain.study_year.general_schedule import GeneralSchedule
from domain.study_year.repositories import GeneralScheduleRepository
from domain.study_year.study_year_base_entity import StudyYearBaseEntity

__all__ = [
    "GENERAL_SCHEDULE_NAME_MAX_LENGTH",
    "GeneralSchedule",
    "GeneralScheduleNotFoundError",
    "GeneralSchedulePeriodError",
    "GeneralScheduleRepository",
    "StudyYearBaseEntity",
]
