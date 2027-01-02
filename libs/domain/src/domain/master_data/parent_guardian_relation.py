"""Parent guardian relation domain entity."""

from __future__ import annotations

from dataclasses import dataclass

from domain.base_entity import BaseEntity


@dataclass(frozen=True, slots=True, kw_only=True)
class ParentGuardianRelation(BaseEntity):
    """Relationship of a parent or guardian to a student."""

    code: str
    name: str
    is_system: bool
