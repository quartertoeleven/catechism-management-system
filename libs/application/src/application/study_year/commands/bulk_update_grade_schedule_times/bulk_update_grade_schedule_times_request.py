"""Request model for bulk updating grade schedule times."""

import uuid
from datetime import time
from typing import Self

from pydantic import BaseModel, model_validator

END_WITH_KEEP_MESSAGE = "end_time must be omitted when keep_end_at is true."


class BulkUpdateGradeScheduleTimesRequest(BaseModel):
    """Payload for bulk updating grade schedule start and end times."""

    schedule_activity_type_id: uuid.UUID
    start_time: time
    keep_end_at: bool = False
    end_time: time | None = None

    @model_validator(mode="after")
    def validate_end_time(self) -> Self:
        """Reject inconsistent end time combinations."""
        if self.keep_end_at and self.end_time is not None:
            raise ValueError(END_WITH_KEEP_MESSAGE)
        return self
