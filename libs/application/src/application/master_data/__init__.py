"""Master data application feature."""

from application.master_data.commands.create_schedule_activity_type.create_schedule_activity_type_command import (
    CreateScheduleActivityTypeCommand,
    CreateScheduleActivityTypeResult,
)
from application.master_data.commands.create_schedule_activity_type.create_schedule_activity_type_command_handler import (
    CreateScheduleActivityTypeCommandHandler,
)
from application.master_data.commands.create_schedule_activity_type.create_schedule_activity_type_request import (
    CreateScheduleActivityTypeRequest,
)
from application.master_data.commands.create_study_year.create_study_year_command import (
    CreateStudyYearCommand,
    CreateStudyYearResult,
)
from application.master_data.commands.create_study_year.create_study_year_command_handler import (
    CreateStudyYearCommandHandler,
)
from application.master_data.commands.create_study_year.create_study_year_request import (
    CreateStudyYearRequest,
)
from application.master_data.commands.set_study_year_current.set_study_year_current_command import (
    SetStudyYearCurrentCommand,
    SetStudyYearCurrentResult,
)
from application.master_data.commands.set_study_year_current.set_study_year_current_command_handler import (
    SetStudyYearCurrentCommandHandler,
)
from application.master_data.commands.toggle_study_year_readonly.toggle_study_year_readonly_command import (
    ToggleStudyYearReadonlyCommand,
    ToggleStudyYearReadonlyResult,
)
from application.master_data.commands.toggle_study_year_readonly.toggle_study_year_readonly_command_handler import (
    ToggleStudyYearReadonlyCommandHandler,
)
from application.master_data.queries.list_schedule_activity_types.list_schedule_activity_types_query import (
    ListScheduleActivityTypesQuery,
    ListScheduleActivityTypesResult,
)
from application.master_data.queries.list_schedule_activity_types.list_schedule_activity_types_query_handler import (
    ListScheduleActivityTypesQueryHandler,
)
from application.master_data.queries.list_schedule_activity_types.list_schedule_activity_types_response import (
    ScheduleActivityTypeListResponse,
)
from application.master_data.queries.list_study_years.list_study_years_query import (
    ListStudyYearsQuery,
    ListStudyYearsResult,
)
from application.master_data.queries.list_study_years.list_study_years_query_handler import (
    ListStudyYearsQueryHandler,
)
from application.master_data.queries.list_study_years.list_study_years_response import (
    StudyYearListResponse,
)
from application.master_data.schedule_activity_type_responses import (
    ScheduleActivityTypeResponse,
)
from application.master_data.schedule_activity_type_views import (
    ScheduleActivityTypeView,
)
from application.master_data.study_year_responses import StudyYearResponse
from application.master_data.study_year_views import StudyYearView

__all__ = [
    "CreateScheduleActivityTypeCommand",
    "CreateScheduleActivityTypeCommandHandler",
    "CreateScheduleActivityTypeRequest",
    "CreateScheduleActivityTypeResult",
    "CreateStudyYearCommand",
    "CreateStudyYearCommandHandler",
    "CreateStudyYearRequest",
    "CreateStudyYearResult",
    "ListScheduleActivityTypesQuery",
    "ListScheduleActivityTypesQueryHandler",
    "ListScheduleActivityTypesResult",
    "ListStudyYearsQuery",
    "ListStudyYearsQueryHandler",
    "ListStudyYearsResult",
    "ScheduleActivityTypeListResponse",
    "ScheduleActivityTypeResponse",
    "ScheduleActivityTypeView",
    "SetStudyYearCurrentCommand",
    "SetStudyYearCurrentCommandHandler",
    "SetStudyYearCurrentResult",
    "StudyYearListResponse",
    "StudyYearResponse",
    "StudyYearView",
    "ToggleStudyYearReadonlyCommand",
    "ToggleStudyYearReadonlyCommandHandler",
    "ToggleStudyYearReadonlyResult",
]
