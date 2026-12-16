"""Study year application feature."""

from application.study_year.commands.create_general_schedule.create_general_schedule_command import (
    CreateGeneralScheduleCommand,
    CreateGeneralScheduleResult,
)
from application.study_year.commands.create_general_schedule.create_general_schedule_command_handler import (
    CreateGeneralScheduleCommandHandler,
)
from application.study_year.commands.create_general_schedule.create_general_schedule_request import (
    CreateGeneralScheduleRequest,
)
from application.study_year.commands.create_grade.create_grade_command import (
    CreateGradeCommand,
    CreateGradeResult,
)
from application.study_year.commands.create_grade.create_grade_command_handler import (
    CreateGradeCommandHandler,
)
from application.study_year.commands.create_grade.create_grade_request import (
    CreateGradeRequest,
)
from application.study_year.commands.update_general_schedule.update_general_schedule_command import (
    UpdateGeneralScheduleCommand,
    UpdateGeneralScheduleResult,
)
from application.study_year.commands.update_general_schedule.update_general_schedule_command_handler import (
    UpdateGeneralScheduleCommandHandler,
)
from application.study_year.commands.update_general_schedule.update_general_schedule_request import (
    UpdateGeneralScheduleRequest,
)
from application.study_year.general_schedule_views import GeneralScheduleView
from application.study_year.grade_views import GradeView
from application.study_year.queries.get_general_schedule.get_general_schedule_query import (
    GetGeneralScheduleQuery,
    GetGeneralScheduleResult,
)
from application.study_year.queries.get_general_schedule.get_general_schedule_query_handler import (
    GetGeneralScheduleQueryHandler,
)
from application.study_year.queries.list_general_schedules.list_general_schedules_query import (
    ListGeneralSchedulesQuery,
    ListGeneralSchedulesResult,
)
from application.study_year.queries.list_general_schedules.list_general_schedules_query_handler import (
    ListGeneralSchedulesQueryHandler,
)
from application.study_year.queries.list_grades.list_grades_query import (
    ListGradesQuery,
    ListGradesResult,
)
from application.study_year.queries.list_grades.list_grades_query_handler import (
    ListGradesQueryHandler,
)

__all__ = [
    "CreateGeneralScheduleCommand",
    "CreateGeneralScheduleCommandHandler",
    "CreateGeneralScheduleRequest",
    "CreateGeneralScheduleResult",
    "CreateGradeCommand",
    "CreateGradeCommandHandler",
    "CreateGradeRequest",
    "CreateGradeResult",
    "GeneralScheduleView",
    "GetGeneralScheduleQuery",
    "GetGeneralScheduleQueryHandler",
    "GetGeneralScheduleResult",
    "GradeView",
    "ListGeneralSchedulesQuery",
    "ListGeneralSchedulesQueryHandler",
    "ListGeneralSchedulesResult",
    "ListGradesQuery",
    "ListGradesQueryHandler",
    "ListGradesResult",
    "UpdateGeneralScheduleCommand",
    "UpdateGeneralScheduleCommandHandler",
    "UpdateGeneralScheduleRequest",
    "UpdateGeneralScheduleResult",
]
