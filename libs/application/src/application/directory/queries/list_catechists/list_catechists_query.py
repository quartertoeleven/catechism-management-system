"""Query listing catechists."""

import uuid
from typing import Final

from cqrs import Request, Response

from application.directory.catechist_views import CatechistView

DEFAULT_CATECHIST_PAGE: Final[int] = 1
MIN_CATECHIST_PAGE_SIZE: Final[int] = 1
DEFAULT_CATECHIST_PAGE_SIZE: Final[int] = 20
MAX_CATECHIST_PAGE_SIZE: Final[int] = 100
PAGE_INVALID_MESSAGE: Final[str] = "page must be at least 1."
PAGE_SIZE_INVALID_MESSAGE: Final[str] = (
    f"page_size must be between 1 and {MAX_CATECHIST_PAGE_SIZE}."
)


class ListCatechistsResult(Response):
    """Catechists returned by the list query."""

    items: list[CatechistView]
    total: int
    page: int
    page_size: int


class ListCatechistsQuery(Request[ListCatechistsResult]):
    """Ask for a filtered page of catechists."""

    include_inactive: bool = False
    is_active: bool | None = None
    assigned: bool | None = None
    query: str | None = None
    ids: list[uuid.UUID] | None = None
    study_year_code: str | None = None
    page: int = DEFAULT_CATECHIST_PAGE
    page_size: int = DEFAULT_CATECHIST_PAGE_SIZE

    def __post_init__(self) -> None:
        """Reject page values outside the supported range."""
        if self.page < DEFAULT_CATECHIST_PAGE:
            raise ValueError(PAGE_INVALID_MESSAGE)
        if not (MIN_CATECHIST_PAGE_SIZE <= self.page_size <= MAX_CATECHIST_PAGE_SIZE):
            raise ValueError(PAGE_SIZE_INVALID_MESSAGE)
