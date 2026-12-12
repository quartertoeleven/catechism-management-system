"""Request model for updating a study year."""

from application.master_data.study_year_fields import StudyYearDetailsFields


class UpdateStudyYearRequest(StudyYearDetailsFields):
    """Payload updating a study year."""
