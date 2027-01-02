"""Command changing the relation of a student parent guardian link."""

from __future__ import annotations

import uuid

from cqrs import Request, Response

from application.directory.student_views import StudentProfileView


class ChangeStudentParentGuardianRelationResult(Response):
    """Student profile after changing a guardian relation."""

    item: StudentProfileView


class ChangeStudentParentGuardianRelationCommand(
    Request[ChangeStudentParentGuardianRelationResult],
):
    """Ask to change the relation of an existing guardian link."""

    student_code: str
    link_id: uuid.UUID
    relation_id: uuid.UUID
