"""Student parent/guardian link domain entity."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import TYPE_CHECKING

from domain.base_entity import BaseEntity
from domain.master_data.parent_guardian_relation import ParentGuardianRelation

if TYPE_CHECKING:
    from domain.directory.parent_guardian import ParentGuardian


@dataclass(frozen=True, slots=True, kw_only=True)
class StudentParentGuardian(BaseEntity):
    """Link between a student and a shared parent/guardian record."""

    student_id: uuid.UUID
    parent_guardian_id: uuid.UUID
    relation_id: uuid.UUID
    relation: ParentGuardianRelation | None = None
    parent_guardian: ParentGuardian | None = None
