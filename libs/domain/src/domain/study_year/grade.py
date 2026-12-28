"""Grade domain entity."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Self

from domain.base_entity import resolve_actor_code, resolve_timestamp
from domain.study_year.constants import (
    GRADE_CODE_MAX_LENGTH,
    GRADE_CODE_SEPARATOR,
)
from domain.study_year.errors import GradeCodeTooLongError
from domain.study_year.study_year_base_entity import StudyYearBaseEntity


def compose_grade_code(study_year_code: str, grade_code: str) -> str:
    """Build the full grade code from a study year code and grade suffix."""
    code = f"{study_year_code}{GRADE_CODE_SEPARATOR}{grade_code}"
    if len(code) > GRADE_CODE_MAX_LENGTH:
        raise GradeCodeTooLongError(
            code=code,
            max_length=GRADE_CODE_MAX_LENGTH,
        )
    return code


@dataclass(frozen=True, slots=True, kw_only=True)
class Grade(StudyYearBaseEntity):
    """Class group within a study year with its catechist leadership."""

    code: str
    name: str
    leader_catechist_id: uuid.UUID
    vice_leader_catechist_id: uuid.UUID
    secretary_catechist_id: uuid.UUID | None
    treasurer_catechist_id: uuid.UUID | None

    def update_details(
        self,
        *,
        name: str,
        leader_catechist_id: uuid.UUID,
        vice_leader_catechist_id: uuid.UUID,
        secretary_catechist_id: uuid.UUID | None,
        treasurer_catechist_id: uuid.UUID | None,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this grade with updated details and audit metadata."""
        return replace(
            self,
            name=name,
            leader_catechist_id=leader_catechist_id,
            vice_leader_catechist_id=vice_leader_catechist_id,
            secretary_catechist_id=secretary_catechist_id,
            treasurer_catechist_id=treasurer_catechist_id,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )
