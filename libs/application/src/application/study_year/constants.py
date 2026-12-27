"""Shared constants for study year application features."""

from typing import Final
from zoneinfo import ZoneInfo

SCHEDULE_TIME_ZONE_NAME: Final[str] = "Asia/Ho_Chi_Minh"
SCHEDULE_TIME_ZONE: Final[ZoneInfo] = ZoneInfo(SCHEDULE_TIME_ZONE_NAME)
