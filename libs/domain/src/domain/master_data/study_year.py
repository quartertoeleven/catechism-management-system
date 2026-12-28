"""Study year domain entity."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from typing import Self

from domain.base_entity import BaseEntity, resolve_actor_code, resolve_timestamp
from domain.master_data.errors import (
    StudyYearCurrentError,
    StudyYearCurrentLockError,
    StudyYearReadonlyError,
)


@dataclass(frozen=True, slots=True, kw_only=True)
class StudyYear(BaseEntity):
    """Academic or catechetical study year."""

    code: str
    name: str
    is_current: bool
    is_readonly: bool

    def ensure_can_be_deleted(self) -> None:
        """Raise when this study year must not be deleted."""
        if self.is_readonly:
            raise StudyYearReadonlyError(self.id)
        if self.is_current:
            raise StudyYearCurrentError(self.id)

    def ensure_can_be_modified(self) -> None:
        """Raise when the study year cannot receive changes."""
        if self.is_readonly:
            raise StudyYearReadonlyError(self.id)

    def ensure_can_be_set_current(self) -> None:
        """Raise when this study year cannot become the current year."""
        if self.is_readonly:
            raise StudyYearReadonlyError(self.id)

    def ensure_can_toggle_readonly(self) -> None:
        """Raise when this study year cannot be locked or unlocked."""
        if self.is_current:
            raise StudyYearCurrentLockError(self.id)

    def update_details(
        self,
        *,
        name: str,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity with an updated name and audit metadata."""
        return replace(
            self,
            name=name,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )

    def set_current(
        self,
        *,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity marked as the current study year."""
        if self.is_current:
            return self
        return replace(
            self,
            is_current=True,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )

    def clear_current(
        self,
        *,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity no longer marked as the current study year."""
        if not self.is_current:
            return self
        return replace(
            self,
            is_current=False,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )

    def toggle_readonly(
        self,
        *,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity with the read-only flag flipped."""
        return replace(
            self,
            is_readonly=not self.is_readonly,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )
