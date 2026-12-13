"""Study year application feature."""

from application.study_year.queries.list_general_schedules.list_general_schedules_query import (
    ListGeneralSchedulesQuery,
    ListGeneralSchedulesResult,
)
from application.study_year.queries.list_general_schedules.list_general_schedules_query_handler import (
    ListGeneralSchedulesQueryHandler,
)

__all__ = [
    "ListGeneralSchedulesQuery",
    "ListGeneralSchedulesQueryHandler",
    "ListGeneralSchedulesResult",
]
