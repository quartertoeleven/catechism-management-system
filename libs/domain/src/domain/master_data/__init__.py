"""Master data domain: shared reference entities."""

from domain.master_data.catechist_title import CatechistTitle
from domain.master_data.contact_type import ContactType
from domain.master_data.errors import (
    CatechistTitleNotFoundError,
    ContactTypeCodeAlreadyExistsError,
    ContactTypeCodeExistsAsSoftDeletedError,
    ContactTypeNotFoundError,
    ContactTypeSystemError,
    ParentGuardianRelationNotFoundError,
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
from domain.master_data.parent_guardian_relation import ParentGuardianRelation
from domain.master_data.repositories import (
    CatechistTitleRepository,
    ContactTypeRepository,
    ParentGuardianRelationRepository,
    ScheduleActivityTypeRepository,
    StudyYearRepository,
)
from domain.master_data.schedule_activity_type import ScheduleActivityType
from domain.master_data.study_year import StudyYear

__all__ = [
    "CatechistTitle",
    "CatechistTitleNotFoundError",
    "CatechistTitleRepository",
    "ContactType",
    "ContactTypeCodeAlreadyExistsError",
    "ContactTypeCodeExistsAsSoftDeletedError",
    "ContactTypeNotFoundError",
    "ContactTypeRepository",
    "ContactTypeSystemError",
    "ParentGuardianRelation",
    "ParentGuardianRelationNotFoundError",
    "ParentGuardianRelationRepository",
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
