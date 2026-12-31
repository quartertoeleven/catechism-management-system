"""Transport-neutral views for units."""

import uuid
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from domain.directory.catechist import Catechist
from domain.study_year.grade import Grade
from domain.study_year.unit import Unit


@dataclass(frozen=True, slots=True)
class UnitCatechistView:
    """Assigned catechist exposed inside a unit."""

    id: uuid.UUID
    code: str
    full_name: str
    title_name: str | None
    saint_name: str | None


@dataclass(frozen=True, slots=True)
class UnitOptionView:
    """Selectable active unit exposed to assignment use cases."""

    id: uuid.UUID
    code: str
    name: str
    grade_code: str
    grade_name: str

    @classmethod
    def from_entity(cls, entity: Unit, grade: Grade) -> UnitOptionView:
        """Build a view from a unit and its grade."""
        return cls(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            grade_code=grade.code,
            grade_name=grade.name,
        )


@dataclass(frozen=True, slots=True)
class UnitView:
    """Unit exposed to the API layer."""

    id: uuid.UUID
    code: str
    name: str
    grade_id: uuid.UUID
    grade_code: str
    grade_name: str
    catechist_ids: tuple[uuid.UUID, ...]
    catechists: tuple[UnitCatechistView, ...]
    created_at: datetime
    updated_at: datetime
    created_by: str | None
    updated_by: str | None
    created_by_name: str | None = None
    updated_by_name: str | None = None

    @classmethod
    def from_entity(
        cls,
        entity: Unit,
        *,
        grade: Grade,
        catechists: Mapping[uuid.UUID, Catechist] | None = None,
        created_by_name: str | None = None,
        updated_by_name: str | None = None,
    ) -> UnitView:
        """Build a view from a unit and resolved references."""
        assigned = catechists or {}
        items = tuple(
            UnitCatechistView(
                id=catechist_id,
                code=assigned[catechist_id].code,
                full_name=assigned[catechist_id].full_name,
                title_name=assigned[catechist_id].title_name,
                saint_name=assigned[catechist_id].saint_name,
            )
            for catechist_id in entity.catechist_ids
            if catechist_id in assigned
        )
        return cls(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            grade_id=grade.id,
            grade_code=grade.code,
            grade_name=grade.name,
            catechist_ids=entity.catechist_ids,
            catechists=items,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_by_name=created_by_name,
            updated_by_name=updated_by_name,
        )
