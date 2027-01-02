"""Handler for the list parent guardian relations query."""

from __future__ import annotations

from cqrs import RequestHandler
from domain.master_data import ParentGuardianRelationRepository

from application.directory.queries.list_parent_guardian_relations.list_parent_guardian_relations_query import (
    ListParentGuardianRelationsQuery,
    ListParentGuardianRelationsResult,
)
from application.directory.student_views import ParentGuardianRelationView


class ListParentGuardianRelationsQueryHandler(
    RequestHandler[
        ListParentGuardianRelationsQuery,
        ListParentGuardianRelationsResult,
    ],
):
    """Read every active parent guardian relation."""

    def __init__(
        self,
        relations: ParentGuardianRelationRepository,
    ) -> None:
        self._relations = relations

    async def handle(
        self,
        request: ListParentGuardianRelationsQuery,
    ) -> ListParentGuardianRelationsResult:
        """Return active relations ordered by code."""
        rows = await self._relations.list(include_inactive=False)
        return ListParentGuardianRelationsResult(
            items=[ParentGuardianRelationView.from_entity(row) for row in rows],
        )
