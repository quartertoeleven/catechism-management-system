"""ORM models and repositories for the master_data schema."""

from infrastructure.persistence.master_data.catechist_title import CatechistTitle
from infrastructure.persistence.master_data.contact_type import ContactType
from infrastructure.persistence.master_data.parent_guardian_relation import (
    ParentGuardianRelation,
)
from infrastructure.persistence.master_data.parent_guardian_relation_repository import (
    SqlAlchemyParentGuardianRelationRepository,
)
from infrastructure.persistence.master_data.repository import (
    SqlAlchemyScheduleActivityTypeRepository,
)
from infrastructure.persistence.master_data.schedule_activity_type import (
    ScheduleActivityType,
)
from infrastructure.persistence.master_data.study_year import StudyYear
from infrastructure.persistence.master_data.study_year_repository import (
    SqlAlchemyStudyYearRepository,
)

__all__ = [
    "CatechistTitle",
    "ContactType",
    "ParentGuardianRelation",
    "ScheduleActivityType",
    "SqlAlchemyParentGuardianRelationRepository",
    "SqlAlchemyScheduleActivityTypeRepository",
    "SqlAlchemyStudyYearRepository",
    "StudyYear",
]
