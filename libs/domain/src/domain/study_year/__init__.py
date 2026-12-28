"""Study year domain: entities owned by a study year."""

from domain.study_year.constants import (
    GENERAL_SCHEDULE_NAME_MAX_LENGTH,
    GRADE_CODE_MAX_LENGTH,
    GRADE_CODE_PATTERN,
    GRADE_CODE_SEPARATOR,
    GRADE_NAME_MAX_LENGTH,
    GRADE_SCHEDULE_NAME_MAX_LENGTH,
)
from domain.study_year.errors import (
    GeneralScheduleNotFoundError,
    GeneralSchedulePeriodError,
    GradeCatechistNotFoundError,
    GradeCodeAlreadyExistsError,
    GradeCodeTooLongError,
    GradeNotFoundError,
    GradeScheduleNotFoundError,
    GradeSchedulePeriodError,
)
from domain.study_year.general_schedule import GeneralSchedule
from domain.study_year.grade import Grade, compose_grade_code
from domain.study_year.grade_schedule import GradeSchedule
from domain.study_year.repositories import (
    GeneralScheduleRepository,
    GradeRepository,
    GradeScheduleRepository,
)
from domain.study_year.study_year_base_entity import StudyYearBaseEntity

__all__ = [
    "GENERAL_SCHEDULE_NAME_MAX_LENGTH",
    "GRADE_CODE_MAX_LENGTH",
    "GRADE_CODE_PATTERN",
    "GRADE_CODE_SEPARATOR",
    "GRADE_NAME_MAX_LENGTH",
    "GRADE_SCHEDULE_NAME_MAX_LENGTH",
    "GeneralSchedule",
    "GeneralScheduleNotFoundError",
    "GeneralSchedulePeriodError",
    "GeneralScheduleRepository",
    "Grade",
    "GradeCatechistNotFoundError",
    "GradeCodeAlreadyExistsError",
    "GradeCodeTooLongError",
    "GradeNotFoundError",
    "GradeRepository",
    "GradeSchedule",
    "GradeScheduleNotFoundError",
    "GradeSchedulePeriodError",
    "GradeScheduleRepository",
    "StudyYearBaseEntity",
    "compose_grade_code",
]
