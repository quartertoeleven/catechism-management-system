"""Request model for updating a schedule activity type."""

from application.master_data.schedule_activity_type_fields import (
    ScheduleActivityTypeDetailsFields,
)


class UpdateScheduleActivityTypeRequest(ScheduleActivityTypeDetailsFields):
    """Payload updating a schedule activity type."""
