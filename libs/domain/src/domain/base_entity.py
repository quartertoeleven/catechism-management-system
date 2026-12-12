"""Shared domain entity base class."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import Self

from domain.constants import SYSTEM_ACTOR_CODE


def resolve_actor_code(actor_code: str | None) -> str:
    """Return the audit code for an actor, falling back to the system actor."""
    return SYSTEM_ACTOR_CODE if actor_code is None else actor_code


def resolve_timestamp(at: datetime | None) -> datetime:
    """Return the given timestamp, or the current UTC time when absent."""
    return datetime.now(UTC) if at is None else at


@dataclass(frozen=True, slots=True, kw_only=True)
class BaseEntity:
    """Common identity, audit and lifecycle fields shared by every entity."""

    id: uuid.UUID
    is_active: bool
    is_deleted: bool
    created_at: datetime
    updated_at: datetime
    created_by: str | None
    updated_by: str | None

    def activate(
        self,
        *,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity marked as active."""
        if self.is_active:
            return self
        return replace(
            self,
            is_active=True,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )

    def deactivate(
        self,
        *,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity marked as inactive."""
        if not self.is_active:
            return self
        return replace(
            self,
            is_active=False,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )

    def delete(
        self,
        *,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity marked as deleted without changing its activity."""
        if self.is_deleted:
            return self
        return replace(
            self,
            is_deleted=True,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )

    def restore(
        self,
        *,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity marked as not deleted without changing its activity."""
        if not self.is_deleted:
            return self
        return replace(
            self,
            is_deleted=False,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )
