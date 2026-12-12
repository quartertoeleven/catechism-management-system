"""Request model for creating a schedule activity type."""

from application.master_data.schedule_activity_type_fields import (
    ScheduleActivityTypeCodeFields,
    ScheduleActivityTypeDetailsFields,
)


class CreateScheduleActivityTypeRequest(
    ScheduleActivityTypeCodeFields,
    ScheduleActivityTypeDetailsFields,
):
    """Payload creating a schedule activity type."""
