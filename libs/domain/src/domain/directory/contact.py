"""Contact domain entity."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from domain.base_entity import BaseEntity
from domain.master_data.contact_type import ContactType


@dataclass(frozen=True, slots=True, kw_only=True)
class Contact(BaseEntity):
    """Contact channel belonging to a person."""

    catechist_id: uuid.UUID
    contact_type_id: uuid.UUID
    value: str
    is_primary: bool
    contact_type: ContactType | None = None
