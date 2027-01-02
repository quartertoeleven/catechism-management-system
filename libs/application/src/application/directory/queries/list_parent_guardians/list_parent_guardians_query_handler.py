"""Handler for the list parent guardians query."""

from __future__ import annotations

from cqrs import RequestHandler
from domain.directory.repositories import ParentGuardianRepository

from application.directory.queries.list_parent_guardians.list_parent_guardians_query import (
    ListParentGuardiansQuery,
    ListParentGuardiansResult,
)
from application.directory.student_views import ParentGuardianView


class ListParentGuardiansQueryHandler(
    RequestHandler[ListParentGuardiansQuery, ListParentGuardiansResult],
):
    """Read a filtered page of parent guardians."""

    def __init__(self, parent_guardians: ParentGuardianRepository) -> None:
        self._parent_guardians = parent_guardians

    async def handle(
        self,
        request: ListParentGuardiansQuery,
    ) -> ListParentGuardiansResult:
        """Return one requested page of parent guardians."""
        total = await self._parent_guardians.count(query=request.query)
        if total == 0:
            return ListParentGuardiansResult(
                items=[],
                total=0,
                page=request.page,
                page_size=request.page_size,
            )

        rows = await self._parent_guardians.list(
            query=request.query,
            limit=request.page_size,
            offset=(request.page - 1) * request.page_size,
        )
        return ListParentGuardiansResult(
            items=[ParentGuardianView.from_entity(row) for row in rows],
            total=total,
            page=request.page,
            page_size=request.page_size,
        )
