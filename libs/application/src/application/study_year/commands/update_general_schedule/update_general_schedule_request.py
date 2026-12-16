"""Request model for updating a general schedule."""

from application.study_year.general_schedule_fields import GeneralScheduleFields


class UpdateGeneralScheduleRequest(GeneralScheduleFields):
    """Payload updating a general schedule."""
