"""Transport-neutral views for study year use cases."""

import uuid
from dataclasses import dataclass
from datetime import datetime

from domain.master_data.study_year import StudyYear


@dataclass(frozen=True, slots=True)
class StudyYearView:
    """Study year exposed to the API layer."""

    id: uuid.UUID
    code: str
    name: str
    is_current: bool
    is_readonly: bool
    is_active: bool

    @classmethod
    def from_entity(cls, entity: StudyYear) -> StudyYearView:
        """Build a view from a domain entity."""
        return cls(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            is_current=entity.is_current,
            is_readonly=entity.is_readonly,
            is_active=entity.is_active,
        )


@dataclass(frozen=True, slots=True)
class StudyYearDetailView:
    """Study year with audit metadata."""

    id: uuid.UUID
    code: str
    name: str
    is_current: bool
    is_readonly: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime
    created_by: str | None
    updated_by: str | None
    created_by_name: str | None = None
    updated_by_name: str | None = None

    @classmethod
    def from_entity(
        cls,
        entity: StudyYear,
        *,
        created_by_name: str | None = None,
        updated_by_name: str | None = None,
    ) -> StudyYearDetailView:
        """Build a detail view from a domain entity and resolved names."""
        return cls(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            is_current=entity.is_current,
            is_readonly=entity.is_readonly,
            is_active=entity.is_active,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_by_name=created_by_name,
            updated_by_name=updated_by_name,
        )
