"""Response model for bulk grade schedule time updates."""

from pydantic import BaseModel


class BulkUpdateGradeScheduleTimesResponse(BaseModel):
    """Count of grade schedules updated by the bulk time update."""

    updated: int
