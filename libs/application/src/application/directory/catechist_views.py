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
    is_active: bool

    @classmethod
    def from_entity(cls, entity: Catechist) -> CatechistView:
        """Build a view from a domain entity."""
        return cls(
            id=entity.id,
            code=entity.code,
            full_name=entity.full_name,
            is_active=entity.is_active,
        )
