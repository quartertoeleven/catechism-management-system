"""Study year application feature."""

from application.study_year.bulk_update_grade_schedule_times_response import (
    BulkUpdateGradeScheduleTimesResponse,
)
from application.study_year.commands.bulk_update_grade_schedule_times.bulk_update_grade_schedule_times_command import (
    BulkUpdateGradeScheduleTimesCommand,
    BulkUpdateGradeScheduleTimesResult,
)
from application.study_year.commands.bulk_update_grade_schedule_times.bulk_update_grade_schedule_times_command_handler import (
    BulkUpdateGradeScheduleTimesCommandHandler,
)
from application.study_year.commands.bulk_update_grade_schedule_times.bulk_update_grade_schedule_times_request import (
    BulkUpdateGradeScheduleTimesRequest,
)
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
from application.study_year.commands.create_grade_schedule.create_grade_schedule_command import (
    CreateGradeScheduleCommand,
    CreateGradeScheduleResult,
)
from application.study_year.commands.create_grade_schedule.create_grade_schedule_command_handler import (
    CreateGradeScheduleCommandHandler,
)
from application.study_year.commands.create_grade_schedule.create_grade_schedule_request import (
    CreateGradeScheduleRequest,
)
from application.study_year.commands.delete_general_schedule.delete_general_schedule_command import (
    DeleteGeneralScheduleCommand,
)
from application.study_year.commands.delete_general_schedule.delete_general_schedule_command_handler import (
    DeleteGeneralScheduleCommandHandler,
)
from application.study_year.commands.delete_grade.delete_grade_command import (
    DeleteGradeCommand,
)
from application.study_year.commands.delete_grade.delete_grade_command_handler import (
    DeleteGradeCommandHandler,
)
from application.study_year.commands.delete_grade_schedule.delete_grade_schedule_command import (
    DeleteGradeScheduleCommand,
)
from application.study_year.commands.delete_grade_schedule.delete_grade_schedule_command_handler import (
    DeleteGradeScheduleCommandHandler,
)
from application.study_year.commands.sync_grade_schedules.sync_grade_schedules_command import (
    SyncGradeSchedulesCommand,
    SyncGradeSchedulesResult,
)
from application.study_year.commands.sync_grade_schedules.sync_grade_schedules_command_handler import (
    SyncGradeSchedulesCommandHandler,
)
from application.study_year.commands.sync_grade_schedules.sync_grade_schedules_request import (
    SyncGradeSchedulesRequest,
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
from application.study_year.commands.update_grade.update_grade_command import (
    UpdateGradeCommand,
    UpdateGradeResult,
)
from application.study_year.commands.update_grade.update_grade_command_handler import (
    UpdateGradeCommandHandler,
)
from application.study_year.commands.update_grade.update_grade_request import (
    UpdateGradeRequest,
)
from application.study_year.commands.update_grade_schedule.update_grade_schedule_command import (
    UpdateGradeScheduleCommand,
    UpdateGradeScheduleResult,
)
from application.study_year.commands.update_grade_schedule.update_grade_schedule_command_handler import (
    UpdateGradeScheduleCommandHandler,
)
from application.study_year.commands.update_grade_schedule.update_grade_schedule_request import (
    UpdateGradeScheduleRequest,
)
from application.study_year.general_schedule_views import GeneralScheduleView
from application.study_year.grade_schedule_views import GradeScheduleView
from application.study_year.grade_views import GradeView
from application.study_year.queries.get_general_schedule.get_general_schedule_query import (
    GetGeneralScheduleQuery,
    GetGeneralScheduleResult,
)
from application.study_year.queries.get_general_schedule.get_general_schedule_query_handler import (
    GetGeneralScheduleQueryHandler,
)
from application.study_year.queries.get_grade_schedule.get_grade_schedule_query import (
    GetGradeScheduleQuery,
    GetGradeScheduleResult,
)
from application.study_year.queries.get_grade_schedule.get_grade_schedule_query_handler import (
    GetGradeScheduleQueryHandler,
)
from application.study_year.queries.list_general_schedules.list_general_schedules_query import (
    ListGeneralSchedulesQuery,
    ListGeneralSchedulesResult,
)
from application.study_year.queries.list_general_schedules.list_general_schedules_query_handler import (
    ListGeneralSchedulesQueryHandler,
)
from application.study_year.queries.list_grade_schedules.list_grade_schedules_query import (
    ListGradeSchedulesQuery,
    ListGradeSchedulesResult,
)
from application.study_year.queries.list_grade_schedules.list_grade_schedules_query_handler import (
    ListGradeSchedulesQueryHandler,
)
from application.study_year.queries.list_grades.list_grades_query import (
    ListGradesQuery,
    ListGradesResult,
)
from application.study_year.queries.list_grades.list_grades_query_handler import (
    ListGradesQueryHandler,
)
from application.study_year.sync_grade_schedules_response import (
    SyncGradeSchedulesResponse,
)

__all__ = [
    "BulkUpdateGradeScheduleTimesCommand",
    "BulkUpdateGradeScheduleTimesCommandHandler",
    "BulkUpdateGradeScheduleTimesRequest",
    "BulkUpdateGradeScheduleTimesResponse",
    "BulkUpdateGradeScheduleTimesResult",
    "CreateGeneralScheduleCommand",
    "CreateGeneralScheduleCommandHandler",
    "CreateGeneralScheduleRequest",
    "CreateGeneralScheduleResult",
    "CreateGradeCommand",
    "CreateGradeCommandHandler",
    "CreateGradeRequest",
    "CreateGradeResult",
    "CreateGradeScheduleCommand",
    "CreateGradeScheduleCommandHandler",
    "CreateGradeScheduleRequest",
    "CreateGradeScheduleResult",
    "DeleteGeneralScheduleCommand",
    "DeleteGeneralScheduleCommandHandler",
    "DeleteGradeCommand",
    "DeleteGradeCommandHandler",
    "DeleteGradeScheduleCommand",
    "DeleteGradeScheduleCommandHandler",
    "GeneralScheduleView",
    "GetGeneralScheduleQuery",
    "GetGeneralScheduleQueryHandler",
    "GetGeneralScheduleResult",
    "GetGradeScheduleQuery",
    "GetGradeScheduleQueryHandler",
    "GetGradeScheduleResult",
    "GradeScheduleView",
    "GradeView",
    "ListGeneralSchedulesQuery",
    "ListGeneralSchedulesQueryHandler",
    "ListGeneralSchedulesResult",
    "ListGradeSchedulesQuery",
    "ListGradeSchedulesQueryHandler",
    "ListGradeSchedulesResult",
    "ListGradesQuery",
    "ListGradesQueryHandler",
    "ListGradesResult",
    "SyncGradeSchedulesCommand",
    "SyncGradeSchedulesCommandHandler",
    "SyncGradeSchedulesRequest",
    "SyncGradeSchedulesResponse",
    "SyncGradeSchedulesResult",
    "UpdateGeneralScheduleCommand",
    "UpdateGeneralScheduleCommandHandler",
    "UpdateGeneralScheduleRequest",
    "UpdateGeneralScheduleResult",
    "UpdateGradeCommand",
    "UpdateGradeCommandHandler",
    "UpdateGradeRequest",
    "UpdateGradeResult",
    "UpdateGradeScheduleCommand",
    "UpdateGradeScheduleCommandHandler",
    "UpdateGradeScheduleRequest",
    "UpdateGradeScheduleResult",
]
