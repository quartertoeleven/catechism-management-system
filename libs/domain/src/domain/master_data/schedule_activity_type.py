"""Schedule activity type domain entity."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from typing import Self

from domain.base_entity import BaseEntity, resolve_actor_code, resolve_timestamp


@dataclass(frozen=True, slots=True, kw_only=True)
class ScheduleActivityType(BaseEntity):
    """Type of activity that can appear on a schedule."""

    code: str
    name: str
    color: str | None
    is_system: bool

    def update_details(
        self,
        *,
        name: str,
        color: str | None,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity with updated editable fields and audit metadata."""
        return replace(
            self,
            name=name,
            color=color,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )
