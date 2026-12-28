"""Request model for updating a grade."""

from application.study_year.grade_fields import GradeDetailsFields


class UpdateGradeRequest(GradeDetailsFields):
    """Payload updating a grade."""
