"""Student code sequence counter repository port."""

from __future__ import annotations

import uuid
from typing import Protocol


class StudentCodeCounterRepository(Protocol):
    """Allocate student code sequence numbers per study year."""

    async def next_sequence(self, study_year_id: uuid.UUID) -> int:
        """Return the next sequence number for the study year."""
        ...
