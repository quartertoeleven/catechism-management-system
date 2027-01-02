"""Command removing a parent guardian link from a student."""

from __future__ import annotations

import uuid

from cqrs import Request, Response

from application.directory.student_views import StudentProfileView


class RemoveStudentParentGuardianResult(Response):
    """Student profile after removing a guardian link."""

    item: StudentProfileView


class RemoveStudentParentGuardianCommand(
    Request[RemoveStudentParentGuardianResult],
):
    """Ask to remove a guardian link without deleting the guardian."""

    student_code: str
    link_id: uuid.UUID
