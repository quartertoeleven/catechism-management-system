"""Shared domain base for entities owned by a study year."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from domain.base_entity import BaseEntity


@dataclass(frozen=True, slots=True, kw_only=True)
class StudyYearBaseEntity(BaseEntity):
    """Base entity linked to the study year that owns it."""

    study_year_id: uuid.UUID
