"""Response model for grade schedule synchronization."""

from pydantic import BaseModel


class SyncGradeSchedulesResponse(BaseModel):
    """Counts of grade schedules created and updated by the sync."""

    created: int
    updated: int
