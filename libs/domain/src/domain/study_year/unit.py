"""Unit domain entity."""

from __future__ import annotations

import uuid
from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Self

from domain.base_entity import resolve_actor_code, resolve_timestamp
from domain.study_year.constants import (
    UNIT_CODE_MAX_LENGTH,
    UNIT_CODE_SEPARATOR,
)
from domain.study_year.errors import UnitCodeTooLongError
from domain.study_year.grade import Grade
from domain.study_year.study_year_base_entity import StudyYearBaseEntity


def compose_unit_code(grade: Grade, unit_code: str) -> str:
    """Build the full unit code from a grade and a unit suffix."""
    code = f"{grade.code}{UNIT_CODE_SEPARATOR}{unit_code}"
    if len(code) > UNIT_CODE_MAX_LENGTH:
        raise UnitCodeTooLongError(
            code=code,
            max_length=UNIT_CODE_MAX_LENGTH,
        )
    return code


def normalize_catechist_ids(
    catechist_ids: Iterable[uuid.UUID],
) -> tuple[uuid.UUID, ...]:
    """Deduplicate and order assigned catechist ids."""
    return tuple(sorted(set(catechist_ids)))


@dataclass(frozen=True, slots=True, kw_only=True)
class Unit(StudyYearBaseEntity):
    """Class unit within a grade with assigned catechists."""

    grade_id: uuid.UUID
    code: str
    name: str
    catechist_ids: tuple[uuid.UUID, ...] = ()

    def update_details(
        self,
        *,
        name: str,
        catechist_ids: Iterable[uuid.UUID],
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this unit with updated details and assignments."""
        return replace(
            self,
            name=name,
            catechist_ids=normalize_catechist_ids(catechist_ids),
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )
