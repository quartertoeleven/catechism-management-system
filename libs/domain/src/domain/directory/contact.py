"""Contact domain entity."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from domain.base_entity import BaseEntity
from domain.directory.errors import InvalidContactOwnerError
from domain.master_data.contact_type import ContactType


@dataclass(frozen=True, slots=True, kw_only=True)
class Contact(BaseEntity):
    """Contact channel belonging to a catechist, student, or parent guardian."""

    contact_type_id: uuid.UUID
    value: str
    is_primary: bool
    catechist_id: uuid.UUID | None = None
    student_id: uuid.UUID | None = None
    parent_guardian_id: uuid.UUID | None = None
    note: str | None = None
    contact_type: ContactType | None = None

    def __post_init__(self) -> None:
        """Ensure the contact has exactly one owning record."""
        owners = (self.catechist_id, self.student_id, self.parent_guardian_id)
        if sum(owner is not None for owner in owners) != 1:
            raise InvalidContactOwnerError()
