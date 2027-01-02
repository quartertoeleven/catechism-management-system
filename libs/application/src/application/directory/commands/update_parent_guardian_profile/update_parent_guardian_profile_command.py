"""Command updating a shared parent guardian profile."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from cqrs import Request, Response

from application.directory.contact_entries import ContactEntry
from application.directory.student_views import ParentGuardianView


@dataclass(frozen=True, slots=True)
class ParentGuardianProfileUpdate:
    """Editable shared profile values for a parent guardian."""

    full_name: str
    saint_name: str | None
    job: str | None
    note: str | None
    contacts: tuple[ContactEntry, ...]


class UpdateParentGuardianProfileResult(Response):
    """Shared parent guardian profile updated by the command."""

    item: ParentGuardianView


class UpdateParentGuardianProfileCommand(
    Request[UpdateParentGuardianProfileResult],
):
    """Ask to update a shared parent guardian profile and contacts."""

    parent_guardian_id: uuid.UUID
    profile: ParentGuardianProfileUpdate
