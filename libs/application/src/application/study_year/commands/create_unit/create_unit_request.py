"""Request model for creating a unit."""

from domain.study_year.constants import GRADE_CODE_MAX_LENGTH
from pydantic import Field

from application.study_year.unit_fields import UnitFields


class CreateUnitRequest(UnitFields):
    """Payload creating a unit."""

    grade_code: str = Field(min_length=1, max_length=GRADE_CODE_MAX_LENGTH)
