"""Student repository port."""

from __future__ import annotations

import uuid
from collections.abc import Collection
from typing import Protocol

from domain.directory.student import Student


class StudentRepository(Protocol):
    """Read and write students."""

    async def get(self, student_id: uuid.UUID) -> Student | None:
        """Return the student with the given id, if any."""
        ...

    async def get_by_code(self, code: str) -> Student | None:
        """Return the non-deleted student with the given code, if any."""
        ...

    async def list(
        self,
        *,
        query: str | None = None,
        is_active: bool | None = None,
        ids: Collection[uuid.UUID] | None = None,
        limit: int,
        offset: int = 0,
    ) -> list[Student]:
        """Return one filtered page of students ordered by name."""
        ...

    async def count(
        self,
        *,
        query: str | None = None,
        is_active: bool | None = None,
        ids: Collection[uuid.UUID] | None = None,
    ) -> int:
        """Return the number of students matching the filters."""
        ...

    async def list_by_parent_guardian(
        self,
        parent_guardian_id: uuid.UUID,
    ) -> list[Student]:
        """Return non-deleted students linked to the parent guardian."""
        ...

    async def add(self, entity: Student) -> None:
        """Add a newly created student."""
        ...

    async def update(self, entity: Student) -> None:
        """Persist profile fields, contacts, and parent guardian links."""
        ...
