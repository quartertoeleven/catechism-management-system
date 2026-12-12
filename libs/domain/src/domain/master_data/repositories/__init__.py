"""Master data repository ports."""

from domain.master_data.repositories.schedule_activity_type import (
    ScheduleActivityTypeRepository,
)
from domain.master_data.repositories.study_year import StudyYearRepository

__all__ = ["ScheduleActivityTypeRepository", "StudyYearRepository"]
