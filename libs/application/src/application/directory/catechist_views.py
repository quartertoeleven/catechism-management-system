"""Transport-neutral views for directory use cases."""

import uuid
from dataclasses import dataclass

from domain.directory.catechist import Catechist


@dataclass(frozen=True, slots=True)
class CatechistView:
    """Catechist exposed to the API layer."""

    id: uuid.UUID
    code: str
    full_name: str
    title_name: str | None
    saint_name: str | None
    is_active: bool

    @classmethod
    def from_entity(cls, entity: Catechist) -> CatechistView:
        """Build a view from a domain entity."""
        return cls(
            id=entity.id,
            code=entity.code,
            full_name=entity.full_name,
            title_name=entity.title_name,
            saint_name=entity.saint_name,
            is_active=entity.is_active,
        )
