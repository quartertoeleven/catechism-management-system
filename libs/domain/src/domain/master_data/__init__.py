"""Master data domain: shared reference entities."""

from domain.master_data.repositories import ScheduleActivityTypeRepository
from domain.master_data.schedule_activity_type import ScheduleActivityType

__all__ = ["ScheduleActivityType", "ScheduleActivityTypeRepository"]
