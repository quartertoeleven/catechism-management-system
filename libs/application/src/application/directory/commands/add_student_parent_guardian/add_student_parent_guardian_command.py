"""Command linking a parent guardian to a student."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from cqrs import Request, Response

from application.directory.contact_entries import ContactEntry
from application.directory.student_views import StudentProfileView


@dataclass(frozen=True, slots=True)
class NewParentGuardianInput:
    """New shared parent guardian values supplied while linking."""

    full_name: str
    saint_name: str | None
    job: str | None
    note: str | None
    contacts: tuple[ContactEntry, ...]


class AddStudentParentGuardianResult(Response):
    """Student profile after linking a parent guardian."""

    item: StudentProfileView


class AddStudentParentGuardianCommand(Request[AddStudentParentGuardianResult]):
    """Ask to link an existing or new parent guardian to a student."""

    student_code: str
    relation_id: uuid.UUID
    parent_guardian_id: uuid.UUID | None
    new_parent_guardian: NewParentGuardianInput | None
