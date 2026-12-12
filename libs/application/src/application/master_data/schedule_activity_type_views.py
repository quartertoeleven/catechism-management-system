"""Transport-neutral views for master data use cases."""

import uuid
from dataclasses import dataclass
from datetime import datetime

from domain.master_data.schedule_activity_type import ScheduleActivityType


@dataclass(frozen=True, slots=True)
class ScheduleActivityTypeView:
    """Schedule activity type exposed to the API layer."""

    id: uuid.UUID
    code: str
    name: str
    color: str | None
    is_system: bool
    is_active: bool

    @classmethod
    def from_entity(cls, entity: ScheduleActivityType) -> ScheduleActivityTypeView:
        """Build a view from a domain entity."""
        return cls(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            color=entity.color,
            is_system=entity.is_system,
            is_active=entity.is_active,
        )


@dataclass(frozen=True, slots=True)
class ScheduleActivityTypeDetailView:
    """Schedule activity type with audit metadata."""

    id: uuid.UUID
    code: str
    name: str
    color: str | None
    is_system: bool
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
        entity: ScheduleActivityType,
        *,
        created_by_name: str | None = None,
        updated_by_name: str | None = None,
    ) -> ScheduleActivityTypeDetailView:
        """Build a detail view from a domain entity and resolved names."""
        return cls(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            color=entity.color,
            is_system=entity.is_system,
            is_active=entity.is_active,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_by_name=created_by_name,
            updated_by_name=updated_by_name,
        )
