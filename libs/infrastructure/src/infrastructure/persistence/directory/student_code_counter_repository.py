"""SQLAlchemy implementation of the student code counter repository."""

from __future__ import annotations

import uuid
from typing import Final

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.directory.student_code_counter import (
    StudentCodeCounter,
)

SEQUENCE_ALLOCATION_ERROR_MESSAGE: Final[str] = (
    "Failed to allocate a student code sequence."
)


class SqlAlchemyStudentCodeCounterRepository:
    """Allocate student sequence numbers with an atomic counter upsert."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def next_sequence(self, study_year_id: uuid.UUID) -> int:
        """Return the next sequence number for the study year."""
        statement = (
            insert(StudentCodeCounter)
            .values(study_year_id=study_year_id, last_sequence=1)
            .on_conflict_do_update(
                index_elements=[StudentCodeCounter.study_year_id],
                set_={
                    "last_sequence": StudentCodeCounter.last_sequence + 1,
                },
            )
            .returning(StudentCodeCounter.last_sequence)
        )
        sequence = await self._session.scalar(statement)
        if sequence is None:
            raise RuntimeError(SEQUENCE_ALLOCATION_ERROR_MESSAGE)
        return sequence
