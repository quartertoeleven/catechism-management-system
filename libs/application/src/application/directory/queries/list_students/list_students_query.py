"""Query listing students."""

from __future__ import annotations

import uuid
from typing import Final

from cqrs import Request, Response

from application.directory.student_views import StudentView

DEFAULT_STUDENT_PAGE: Final[int] = 1
MIN_STUDENT_PAGE_SIZE: Final[int] = 1
DEFAULT_STUDENT_PAGE_SIZE: Final[int] = 20
MAX_STUDENT_PAGE_SIZE: Final[int] = 100
PAGE_INVALID_MESSAGE: Final[str] = "page must be at least 1."
PAGE_SIZE_INVALID_MESSAGE: Final[str] = (
    f"page_size must be between 1 and {MAX_STUDENT_PAGE_SIZE}."
)


class ListStudentsResult(Response):
    """Students returned by the list query."""

    items: list[StudentView]
    total: int
    page: int
    page_size: int


class ListStudentsQuery(Request[ListStudentsResult]):
    """Ask for a filtered page of students."""

    query: str | None = None
    is_active: bool | None = None
    ids: list[uuid.UUID] | None = None
    page: int = DEFAULT_STUDENT_PAGE
    page_size: int = DEFAULT_STUDENT_PAGE_SIZE

    def __post_init__(self) -> None:
        """Reject page values outside the supported range."""
        if self.page < DEFAULT_STUDENT_PAGE:
            raise ValueError(PAGE_INVALID_MESSAGE)
        if not (MIN_STUDENT_PAGE_SIZE <= self.page_size <= MAX_STUDENT_PAGE_SIZE):
            raise ValueError(PAGE_SIZE_INVALID_MESSAGE)
