"""Response models for catechist use cases."""

import uuid
from typing import Self

from pydantic import BaseModel

from application.directory.catechist_views import CatechistView


class CatechistResponse(BaseModel):
    """Catechist returned by the API."""

    id: uuid.UUID
    code: str
    full_name: str
    title_name: str | None
    saint_name: str | None
    is_active: bool

    @classmethod
    def from_view(cls, view: CatechistView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            full_name=view.full_name,
            title_name=view.title_name,
            saint_name=view.saint_name,
            is_active=view.is_active,
        )
