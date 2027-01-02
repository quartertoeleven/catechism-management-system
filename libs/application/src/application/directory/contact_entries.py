"""Shared contact input and builder helpers for student and guardian flows."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from domain.directory.contact import Contact
from domain.directory.errors import ContactTypeUnavailableError
from domain.master_data.contact_type import ContactType
from domain.master_data.repositories import ContactTypeRepository

OwnerField = Literal["student_id", "parent_guardian_id"]


@dataclass(frozen=True, slots=True)
class ContactEntry:
    """Contact values supplied by a profile or guardian update."""

    id: uuid.UUID | None
    contact_type_id: uuid.UUID
    value: str
    is_primary: bool
    note: str | None


async def load_active_contact_types(
    repository: ContactTypeRepository,
    entries: tuple[ContactEntry, ...],
) -> dict[uuid.UUID, ContactType]:
    """Load and validate every contact type referenced by the entries."""
    loaded: dict[uuid.UUID, ContactType] = {}
    for contact_type_id in {entry.contact_type_id for entry in entries}:
        contact_type = await repository.get(contact_type_id)
        if contact_type is None or not contact_type.is_active:
            raise ContactTypeUnavailableError(contact_type_id)
        loaded[contact_type_id] = contact_type
    return loaded


def build_contacts(
    *,
    entries: tuple[ContactEntry, ...],
    existing_contacts: dict[uuid.UUID, Contact],
    contact_types: dict[uuid.UUID, ContactType],
    owner_field: OwnerField,
    owner_id: uuid.UUID,
    actor_code: str,
    at: datetime,
    missing_contact_error: Callable[[uuid.UUID], Exception],
) -> tuple[Contact, ...]:
    """Build contact entities while preserving audit fields of existing rows."""
    contacts: list[Contact] = []
    for entry in entries:
        contact_type = contact_types[entry.contact_type_id]
        if entry.id is not None:
            current = existing_contacts.get(entry.id)
            if current is None:
                raise missing_contact_error(entry.id)
            contacts.append(
                _contact_entity(
                    contact_id=current.id,
                    contact_type_id=entry.contact_type_id,
                    value=entry.value,
                    is_primary=entry.is_primary,
                    note=entry.note,
                    contact_type=contact_type,
                    owner_field=owner_field,
                    owner_id=owner_id,
                    actor_code=actor_code,
                    at=at,
                    created_at=current.created_at,
                    created_by=current.created_by,
                    is_active=current.is_active,
                    is_deleted=False,
                )
            )
            continue
        contacts.append(
            _contact_entity(
                contact_id=uuid.uuid7(),
                contact_type_id=entry.contact_type_id,
                value=entry.value,
                is_primary=entry.is_primary,
                note=entry.note,
                contact_type=contact_type,
                owner_field=owner_field,
                owner_id=owner_id,
                actor_code=actor_code,
                at=at,
                created_at=at,
                created_by=actor_code,
                is_active=True,
                is_deleted=False,
            )
        )
    return tuple(contacts)


def _contact_entity(
    *,
    contact_id: uuid.UUID,
    contact_type_id: uuid.UUID,
    value: str,
    is_primary: bool,
    note: str | None,
    contact_type: ContactType,
    owner_field: OwnerField,
    owner_id: uuid.UUID,
    actor_code: str,
    at: datetime,
    created_at: datetime,
    created_by: str | None,
    is_active: bool,
    is_deleted: bool,
) -> Contact:
    return Contact(
        id=contact_id,
        is_active=is_active,
        is_deleted=is_deleted,
        created_at=created_at,
        updated_at=at,
        created_by=created_by,
        updated_by=actor_code,
        catechist_id=None,
        student_id=owner_id if owner_field == "student_id" else None,
        parent_guardian_id=(owner_id if owner_field == "parent_guardian_id" else None),
        contact_type_id=contact_type_id,
        value=value,
        is_primary=is_primary,
        note=note,
        contact_type=contact_type,
    )
