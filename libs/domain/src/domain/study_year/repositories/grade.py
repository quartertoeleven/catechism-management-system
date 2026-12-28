"""Grade repository port."""

from __future__ import annotations

import uuid
from typing import Protocol

from domain.study_year.grade import Grade


class GradeRepository(Protocol):
    """Read and write grades."""

    async def list_by_study_year(
        self,
        study_year_id: uuid.UUID,
    ) -> list[Grade]:
        """Return grades for a study year ordered by code."""
        ...

    async def add(self, entity: Grade) -> None:
        """Add a newly created grade."""
        ...

    async def get(self, grade_id: uuid.UUID) -> Grade | None:
        """Return the grade with the given id, if any."""
        ...

    async def get_by_code(self, grade_code: str) -> Grade | None:
        """Return the active grade with the given code, if any."""
        ...

    async def get_by_code_including_deleted(
        self,
        grade_code: str,
    ) -> Grade | None:
        """Return the grade with the given code, including soft-deleted ones."""
        ...

    async def update(self, entity: Grade) -> None:
        """Persist changes made to an existing grade."""
        ...

    async def delete(self, entity: Grade) -> None:
        """Soft-delete an existing grade."""
        ...

    async def restore(self, entity: Grade) -> None:
        """Clear the soft-delete marker of a grade."""
        ...
