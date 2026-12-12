"""Master data domain: shared reference entities."""

from domain.master_data.errors import (
    ScheduleActivityTypeCodeAlreadyExistsError,
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeSystemError,
    StudyYearCodeAlreadyExistsError,
    StudyYearCurrentError,
    StudyYearCurrentLockError,
    StudyYearNotFoundError,
    StudyYearReadonlyError,
)
from domain.master_data.repositories import (
    ScheduleActivityTypeRepository,
    StudyYearRepository,
)
from domain.master_data.schedule_activity_type import ScheduleActivityType
from domain.master_data.study_year import StudyYear

__all__ = [
    "ScheduleActivityType",
    "ScheduleActivityTypeCodeAlreadyExistsError",
    "ScheduleActivityTypeNotFoundError",
    "ScheduleActivityTypeRepository",
    "ScheduleActivityTypeSystemError",
    "StudyYear",
    "StudyYearCodeAlreadyExistsError",
    "StudyYearCurrentError",
    "StudyYearCurrentLockError",
    "StudyYearNotFoundError",
    "StudyYearReadonlyError",
    "StudyYearRepository",
]
