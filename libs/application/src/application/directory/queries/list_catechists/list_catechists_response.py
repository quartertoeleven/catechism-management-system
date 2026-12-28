"""Response models for the list catechists query."""

from collections.abc import Iterable
from typing import Self

from pydantic import BaseModel

from application.directory.catechist_responses import CatechistResponse
from application.directory.catechist_views import CatechistView


class CatechistListResponse(BaseModel):
    """Collection of catechists."""

    items: list[CatechistResponse]

    @classmethod
    def from_views(cls, views: Iterable[CatechistView]) -> Self:
        """Build a list response from use-case views."""
        return cls(
            items=[CatechistResponse.from_view(view) for view in views],
        )
