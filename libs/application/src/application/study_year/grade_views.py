"""Transport-neutral view for grades."""

import uuid
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from domain.study_year.grade import Grade


@dataclass(frozen=True, slots=True)
class GradeView:
    """Grade exposed to the API layer."""

    id: uuid.UUID
    code: str
    name: str
    leader_catechist_id: uuid.UUID
    vice_leader_catechist_id: uuid.UUID
    secretary_catechist_id: uuid.UUID | None
    treasurer_catechist_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime
    created_by: str | None
    updated_by: str | None
    leader_catechist_name: str | None = None
    vice_leader_catechist_name: str | None = None
    secretary_catechist_name: str | None = None
    treasurer_catechist_name: str | None = None
    unit_count: int = 0
    created_by_name: str | None = None
    updated_by_name: str | None = None

    @classmethod
    def from_entity(
        cls,
        entity: Grade,
        *,
        catechist_names: Mapping[uuid.UUID, str] | None = None,
        unit_count: int = 0,
        created_by_name: str | None = None,
        updated_by_name: str | None = None,
    ) -> GradeView:
        """Build a view from a grade and resolved catechist names."""
        names = catechist_names or {}
        return cls(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            leader_catechist_id=entity.leader_catechist_id,
            vice_leader_catechist_id=entity.vice_leader_catechist_id,
            secretary_catechist_id=entity.secretary_catechist_id,
            treasurer_catechist_id=entity.treasurer_catechist_id,
            leader_catechist_name=names.get(entity.leader_catechist_id),
            vice_leader_catechist_name=names.get(entity.vice_leader_catechist_id),
            secretary_catechist_name=(
                None
                if entity.secretary_catechist_id is None
                else names.get(entity.secretary_catechist_id)
            ),
            treasurer_catechist_name=(
                None
                if entity.treasurer_catechist_id is None
                else names.get(entity.treasurer_catechist_id)
            ),
            unit_count=unit_count,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_by_name=created_by_name,
            updated_by_name=updated_by_name,
        )
