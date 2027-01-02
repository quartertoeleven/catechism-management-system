"""Query listing parent guardian relations."""

from __future__ import annotations

from cqrs import Request, Response

from application.directory.student_views import ParentGuardianRelationView


class ListParentGuardianRelationsResult(Response):
    """Parent guardian relations returned by the query."""

    items: list[ParentGuardianRelationView]


class ListParentGuardianRelationsQuery(
    Request[ListParentGuardianRelationsResult],
):
    """Ask for active parent guardian relations."""
