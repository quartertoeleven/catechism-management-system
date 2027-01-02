"""Query listing students linked to a parent guardian."""

from __future__ import annotations

import uuid

from cqrs import Request, Response

from application.directory.student_views import StudentView


class ListParentGuardianStudentsResult(Response):
    """Students linked to the parent guardian."""

    items: list[StudentView]


class ListParentGuardianStudentsQuery(
    Request[ListParentGuardianStudentsResult],
):
    """Ask for students linked to a parent guardian."""

    parent_guardian_id: uuid.UUID
