"""Study year domain: entities owned by a study year."""

from domain.study_year.constants import (
    GENERAL_SCHEDULE_NAME_MAX_LENGTH,
    GRADE_CODE_MAX_LENGTH,
    GRADE_CODE_PATTERN,
    GRADE_CODE_SEPARATOR,
    GRADE_NAME_MAX_LENGTH,
    GRADE_SCHEDULE_NAME_MAX_LENGTH,
    UNIT_CODE_MAX_LENGTH,
    UNIT_CODE_PATTERN,
    UNIT_CODE_SEPARATOR,
    UNIT_NAME_MAX_LENGTH,
)
from domain.study_year.errors import (
    GeneralScheduleNotFoundError,
    GeneralSchedulePeriodError,
    GradeCatechistNotFoundError,
    GradeCodeAlreadyExistsError,
    GradeCodeExistsAsSoftDeletedError,
    GradeCodeTooLongError,
    GradeNotFoundError,
    GradeScheduleNotFoundError,
    GradeSchedulePeriodError,
    UnitCatechistNotFoundError,
    UnitCodeAlreadyExistsError,
    UnitCodeExistsAsSoftDeletedError,
    UnitCodeTooLongError,
    UnitGradeNotFoundError,
    UnitNotFoundError,
)
from domain.study_year.general_schedule import GeneralSchedule
from domain.study_year.grade import Grade, compose_grade_code
from domain.study_year.grade_schedule import GradeSchedule
from domain.study_year.repositories import (
    GeneralScheduleRepository,
    GradeRepository,
    GradeScheduleRepository,
    UnitRepository,
)
from domain.study_year.study_year_base_entity import StudyYearBaseEntity
from domain.study_year.unit import (
    Unit,
    compose_unit_code,
    normalize_catechist_ids,
)

__all__ = [
    "GENERAL_SCHEDULE_NAME_MAX_LENGTH",
    "GRADE_CODE_MAX_LENGTH",
    "GRADE_CODE_PATTERN",
    "GRADE_CODE_SEPARATOR",
    "GRADE_NAME_MAX_LENGTH",
    "GRADE_SCHEDULE_NAME_MAX_LENGTH",
    "UNIT_CODE_MAX_LENGTH",
    "UNIT_CODE_PATTERN",
    "UNIT_CODE_SEPARATOR",
    "UNIT_NAME_MAX_LENGTH",
    "GeneralSchedule",
    "GeneralScheduleNotFoundError",
    "GeneralSchedulePeriodError",
    "GeneralScheduleRepository",
    "Grade",
    "GradeCatechistNotFoundError",
    "GradeCodeAlreadyExistsError",
    "GradeCodeExistsAsSoftDeletedError",
    "GradeCodeTooLongError",
    "GradeNotFoundError",
    "GradeRepository",
    "GradeSchedule",
    "GradeScheduleNotFoundError",
    "GradeSchedulePeriodError",
    "GradeScheduleRepository",
    "StudyYearBaseEntity",
    "Unit",
    "UnitCatechistNotFoundError",
    "UnitCodeAlreadyExistsError",
    "UnitCodeExistsAsSoftDeletedError",
    "UnitCodeTooLongError",
    "UnitGradeNotFoundError",
    "UnitNotFoundError",
    "UnitRepository",
    "compose_grade_code",
    "compose_unit_code",
    "normalize_catechist_ids",
]
