"""Request model for creating a grade schedule."""

from application.study_year.grade_schedule_fields import GradeScheduleFields


class CreateGradeScheduleRequest(GradeScheduleFields):
    """Payload creating a grade schedule."""
