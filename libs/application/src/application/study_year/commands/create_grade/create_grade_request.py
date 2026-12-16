"""Request model for creating a grade."""

from application.study_year.grade_fields import GradeFields


class CreateGradeRequest(GradeFields):
    """Payload creating a grade."""
