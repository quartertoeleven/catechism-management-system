"""Response models for the list catechists query."""

from collections.abc import Iterable
from typing import Self

from pydantic import BaseModel

from application.directory.catechist_responses import CatechistResponse
from application.directory.catechist_views import CatechistView


class CatechistListResponse(BaseModel):
    """One page of catechists."""

    items: list[CatechistResponse]
    total: int
    page: int
    page_size: int

    @classmethod
    def from_views(
        cls,
        views: Iterable[CatechistView],
        *,
        total: int,
        page: int,
        page_size: int,
    ) -> Self:
        """Build a paged list response from use-case views."""
        return cls(
            items=[CatechistResponse.from_view(view) for view in views],
            total=total,
            page=page,
            page_size=page_size,
        )
