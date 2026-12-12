"""Request model for creating a study year."""

from application.master_data.study_year_fields import (
    StudyYearCodeFields,
    StudyYearDetailsFields,
)


class CreateStudyYearRequest(StudyYearCodeFields, StudyYearDetailsFields):
    """Payload creating a study year."""
