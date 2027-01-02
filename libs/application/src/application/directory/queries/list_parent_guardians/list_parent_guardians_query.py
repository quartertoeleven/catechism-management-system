"""Query listing parent guardians."""

from __future__ import annotations

from typing import Final

from cqrs import Request, Response

from application.directory.student_views import ParentGuardianView

DEFAULT_PARENT_GUARDIAN_PAGE: Final[int] = 1
MIN_PARENT_GUARDIAN_PAGE_SIZE: Final[int] = 1
DEFAULT_PARENT_GUARDIAN_PAGE_SIZE: Final[int] = 20
MAX_PARENT_GUARDIAN_PAGE_SIZE: Final[int] = 100
PAGE_INVALID_MESSAGE: Final[str] = "page must be at least 1."
PAGE_SIZE_INVALID_MESSAGE: Final[str] = (
    f"page_size must be between 1 and {MAX_PARENT_GUARDIAN_PAGE_SIZE}."
)


class ListParentGuardiansResult(Response):
    """Parent guardians returned by the list query."""

    items: list[ParentGuardianView]
    total: int
    page: int
    page_size: int


class ListParentGuardiansQuery(Request[ListParentGuardiansResult]):
    """Ask for a filtered page of parent guardians."""

    query: str | None = None
    page: int = DEFAULT_PARENT_GUARDIAN_PAGE
    page_size: int = DEFAULT_PARENT_GUARDIAN_PAGE_SIZE

    def __post_init__(self) -> None:
        """Reject page values outside the supported range."""
        if self.page < DEFAULT_PARENT_GUARDIAN_PAGE:
            raise ValueError(PAGE_INVALID_MESSAGE)
        if not (
            MIN_PARENT_GUARDIAN_PAGE_SIZE
            <= self.page_size
            <= MAX_PARENT_GUARDIAN_PAGE_SIZE
        ):
            raise ValueError(PAGE_SIZE_INVALID_MESSAGE)
