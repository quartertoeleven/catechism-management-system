"""Request model for restoring a unit."""

from domain.study_year.constants import GRADE_CODE_MAX_LENGTH
from pydantic import BaseModel, Field


class RestoreUnitRequest(BaseModel):
    """Payload restoring a soft-deleted unit."""

    grade_code: str = Field(min_length=1, max_length=GRADE_CODE_MAX_LENGTH)
