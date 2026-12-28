"""Master data domain: shared reference entities."""

from domain.master_data.errors import (
    ScheduleActivityTypeCodeAlreadyExistsError,
    ScheduleActivityTypeCodeExistsAsSoftDeletedError,
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeSystemError,
    StudyYearCodeAlreadyExistsError,
    StudyYearCodeExistsAsSoftDeletedError,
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
    "ScheduleActivityTypeCodeExistsAsSoftDeletedError",
    "ScheduleActivityTypeNotFoundError",
    "ScheduleActivityTypeRepository",
    "ScheduleActivityTypeSystemError",
    "StudyYear",
    "StudyYearCodeAlreadyExistsError",
    "StudyYearCodeExistsAsSoftDeletedError",
    "StudyYearCurrentError",
    "StudyYearCurrentLockError",
    "StudyYearNotFoundError",
    "StudyYearReadonlyError",
    "StudyYearRepository",
]
