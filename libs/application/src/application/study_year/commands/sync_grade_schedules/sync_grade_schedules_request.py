"""Request model for syncing grade schedules."""

import uuid
from datetime import date
from typing import Final, Self

from pydantic import BaseModel, Field, model_validator

DATE_RANGE_INVALID_MESSAGE: Final[str] = "date_from must not be after date_to."


class SyncGradeSchedulesRequest(BaseModel):
    """Payload syncing grade schedules from general schedules."""

    date_from: date | None = None
    date_to: date | None = None
    schedule_activity_type_ids: list[uuid.UUID] = Field(min_length=1)
    sync_name: bool = True
    sync_start_time: bool = True
    sync_end_time: bool = True
    sync_detail: bool = True
    create_end_time: bool = True
    create_detail: bool = True

    @model_validator(mode="after")
    def validate_date_range(self) -> Self:
        """Reject an inverted date range."""
        if (
            self.date_from is not None
            and self.date_to is not None
            and self.date_from > self.date_to
        ):
            raise ValueError(DATE_RANGE_INVALID_MESSAGE)
        return self
