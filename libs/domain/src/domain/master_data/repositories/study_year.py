"""Study year repository port."""

from __future__ import annotations

import uuid
from typing import Protocol

from domain.master_data.study_year import StudyYear


class StudyYearRepository(Protocol):
    """Read and write study years."""

    async def get(self, study_year_id: uuid.UUID) -> StudyYear | None:
        """Return the study year with the given id, if any."""
        ...

    async def get_by_code(self, code: str) -> StudyYear | None:
        """Return the active study year with the given code, if any."""
        ...

    async def get_by_code_including_deleted(
        self,
        code: str,
    ) -> StudyYear | None:
        """Return the study year with the given code, including deleted ones."""
        ...

    async def get_current(self) -> StudyYear | None:
        """Return the current study year, if any."""
        ...

    async def list(
        self,
        *,
        include_inactive: bool = False,
    ) -> list[StudyYear]:
        """Return study years ordered by code."""
        ...

    async def add(self, entity: StudyYear) -> None:
        """Add a newly created study year to the collection."""
        ...

    async def update(self, entity: StudyYear) -> None:
        """Persist changes made to an existing study year."""
        ...

    async def delete(self, entity: StudyYear) -> None:
        """Soft-delete a study year."""
        ...

    async def restore(self, entity: StudyYear) -> None:
        """Clear the soft-delete marker of a study year."""
        ...
