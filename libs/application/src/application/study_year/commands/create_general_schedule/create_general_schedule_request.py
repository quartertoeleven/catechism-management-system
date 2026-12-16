"""Request model for creating a general schedule."""

from application.study_year.general_schedule_fields import GeneralScheduleFields


class CreateGeneralScheduleRequest(GeneralScheduleFields):
    """Payload creating a general schedule."""
