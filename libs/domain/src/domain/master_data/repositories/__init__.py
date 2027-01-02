"""Master data repository ports."""

from domain.master_data.repositories.catechist_title import CatechistTitleRepository
from domain.master_data.repositories.contact_type import ContactTypeRepository
from domain.master_data.repositories.parent_guardian_relation import (
    ParentGuardianRelationRepository,
)
from domain.master_data.repositories.schedule_activity_type import (
    ScheduleActivityTypeRepository,
)
from domain.master_data.repositories.study_year import StudyYearRepository

__all__ = [
    "CatechistTitleRepository",
    "ContactTypeRepository",
    "ParentGuardianRelationRepository",
    "ScheduleActivityTypeRepository",
    "StudyYearRepository",
]
