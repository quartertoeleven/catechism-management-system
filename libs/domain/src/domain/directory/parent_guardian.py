"""Parent or guardian domain entity."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from typing import Self

from domain.base_entity import BaseEntity, resolve_actor_code, resolve_timestamp
from domain.directory.contact import Contact
from domain.directory.validation import validate_contacts


@dataclass(frozen=True, slots=True, kw_only=True)
class ParentGuardian(BaseEntity):
    """Shared parent or guardian person record."""

    full_name: str
    saint_name: str | None = None
    job: str | None = None
    note: str | None = None
    contacts: tuple[Contact, ...] = ()

    def update_profile(
        self,
        *,
        saint_name: str | None,
        full_name: str,
        job: str | None,
        note: str | None,
        contacts: tuple[Contact, ...],
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity with updated profile fields and audit metadata."""
        validate_contacts(contacts)
        return replace(
            self,
            saint_name=saint_name,
            full_name=full_name,
            job=job,
            note=note,
            contacts=contacts,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )
