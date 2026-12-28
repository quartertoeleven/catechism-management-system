"""Request model for updating a grade schedule."""

from application.study_year.grade_schedule_fields import GradeScheduleFields


class UpdateGradeScheduleRequest(GradeScheduleFields):
    """Payload updating a grade schedule."""
