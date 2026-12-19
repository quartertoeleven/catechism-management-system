"""Study year repository ports."""

from domain.study_year.repositories.general_schedule import GeneralScheduleRepository
from domain.study_year.repositories.grade import GradeRepository
from domain.study_year.repositories.grade_schedule import GradeScheduleRepository

__all__ = [
    "GeneralScheduleRepository",
    "GradeRepository",
    "GradeScheduleRepository",
]
