"""Grade schedule controller."""

import uuid
from typing import Annotated, Final

from application.common.auth import Session
from application.study_year.bulk_update_grade_schedule_times_response import (
    BulkUpdateGradeScheduleTimesResponse,
)
from application.study_year.commands.bulk_update_grade_schedule_times.bulk_update_grade_schedule_times_command import (
    BulkUpdateGradeScheduleTimesCommand,
)
from application.study_year.commands.bulk_update_grade_schedule_times.bulk_update_grade_schedule_times_request import (
    BulkUpdateGradeScheduleTimesRequest,
)
from application.study_year.commands.create_grade_schedule.create_grade_schedule_command import (
    CreateGradeScheduleCommand,
)
from application.study_year.commands.create_grade_schedule.create_grade_schedule_request import (
    CreateGradeScheduleRequest,
)
from application.study_year.commands.delete_grade_schedule.delete_grade_schedule_command import (
    DeleteGradeScheduleCommand,
)
from application.study_year.commands.sync_grade_schedules.sync_grade_schedules_command import (
    SyncGradeSchedulesCommand,
)
from application.study_year.commands.sync_grade_schedules.sync_grade_schedules_request import (
    SyncGradeSchedulesRequest,
)
from application.study_year.commands.update_grade_schedule.update_grade_schedule_command import (
    UpdateGradeScheduleCommand,
)
from application.study_year.commands.update_grade_schedule.update_grade_schedule_request import (
    UpdateGradeScheduleRequest,
)
from application.study_year.grade_schedule_responses import (
    GradeScheduleListResponse,
    GradeScheduleResponse,
)
from application.study_year.queries.get_grade_schedule.get_grade_schedule_query import (
    GetGradeScheduleQuery,
)
from application.study_year.queries.list_grade_schedules.list_grade_schedules_query import (
    ListGradeSchedulesQuery,
)
from application.study_year.sync_grade_schedules_response import (
    SyncGradeSchedulesResponse,
)
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from domain.master_data.errors import (
    ScheduleActivityTypeNotFoundError,
    StudyYearNotFoundError,
    StudyYearReadonlyError,
)
from domain.study_year.errors import (
    GeneralScheduleNotFoundError,
    GradeNotFoundError,
    GradeScheduleNotFoundError,
    GradeSchedulePeriodError,
)
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from admin_dashboard_api.dependencies import require_session

STUDY_YEAR_NOT_FOUND_DETAIL: Final[str] = "study_year_not_found"
GRADE_NOT_FOUND_DETAIL: Final[str] = "grade_not_found"
ACTIVITY_TYPE_NOT_FOUND_DETAIL: Final[str] = "schedule_activity_type_not_found"
STUDY_YEAR_READONLY_DETAIL: Final[str] = "study_year_readonly"
PERIOD_INVALID_DETAIL: Final[str] = "grade_schedule_period_invalid"
SCHEDULE_NOT_FOUND_DETAIL: Final[str] = "grade_schedule_not_found"
GENERAL_SCHEDULE_NOT_FOUND_DETAIL: Final[str] = "general_schedule_not_found"

router = APIRouter(tags=["grade-schedules"])


class ApiErrorResponse(BaseModel):
    """Error body returned by the API."""

    detail: str


@router.get(
    "/study-years/{study_year_code}/grades/{grade_code}/grade-schedules",
    response_model=GradeScheduleListResponse,
    operation_id="list_grade_schedules",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year or grade does not exist.",
        },
    },
)
@inject
async def list_grade_schedules(
    study_year_code: str,
    grade_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GradeScheduleListResponse:
    """Return every grade schedule for a grade in a study year."""
    try:
        result = await mediator.send(
            ListGradeSchedulesQuery(
                study_year_code=study_year_code,
                grade_code=grade_code,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except GradeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=GRADE_NOT_FOUND_DETAIL,
        ) from error

    return GradeScheduleListResponse.from_views(
        result.study_year,
        result.items,
    )


@router.post(
    "/study-years/{study_year_code}/grades/{grade_code}/grade-schedules/sync",
    response_model=SyncGradeSchedulesResponse,
    operation_id="sync_grade_schedules",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year or grade does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": (
                "The request is invalid or a synced schedule ends before it starts."
            ),
        },
    },
)
@inject
async def sync_grade_schedules(
    study_year_code: str,
    grade_code: str,
    payload: SyncGradeSchedulesRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> SyncGradeSchedulesResponse:
    """Sync grade schedules from the study year's general schedules."""
    try:
        result = await mediator.send(
            SyncGradeSchedulesCommand(
                study_year_code=study_year_code,
                grade_code=grade_code,
                date_from=payload.date_from,
                date_to=payload.date_to,
                schedule_activity_type_ids=payload.schedule_activity_type_ids,
                sync_name=payload.sync_name,
                sync_start_time=payload.sync_start_time,
                sync_end_time=payload.sync_end_time,
                sync_detail=payload.sync_detail,
                create_end_time=payload.create_end_time,
                create_detail=payload.create_detail,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except GradeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=GRADE_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
    except GradeSchedulePeriodError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=PERIOD_INVALID_DETAIL,
        ) from error

    return SyncGradeSchedulesResponse(
        created=result.created,
        updated=result.updated,
    )


@router.post(
    "/study-years/{study_year_code}/grades/{grade_code}/grade-schedules/bulk-time-update",
    response_model=BulkUpdateGradeScheduleTimesResponse,
    operation_id="bulk_update_grade_schedule_times",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year, grade or activity type does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": (
                "The request is invalid or a schedule ends before it starts."
            ),
        },
    },
)
@inject
async def bulk_update_grade_schedule_times(
    study_year_code: str,
    grade_code: str,
    payload: BulkUpdateGradeScheduleTimesRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> BulkUpdateGradeScheduleTimesResponse:
    """Bulk update start and end times for grade schedules of a type."""
    try:
        result = await mediator.send(
            BulkUpdateGradeScheduleTimesCommand(
                study_year_code=study_year_code,
                grade_code=grade_code,
                schedule_activity_type_id=payload.schedule_activity_type_id,
                start_time=payload.start_time,
                keep_end_at=payload.keep_end_at,
                end_time=payload.end_time,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except GradeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=GRADE_NOT_FOUND_DETAIL,
        ) from error
    except ScheduleActivityTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ACTIVITY_TYPE_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
    except GradeSchedulePeriodError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=PERIOD_INVALID_DETAIL,
        ) from error

    return BulkUpdateGradeScheduleTimesResponse(updated=result.updated)


@router.post(
    "/study-years/{study_year_code}/grades/{grade_code}/grade-schedules",
    response_model=GradeScheduleResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_grade_schedule",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": (
                "The study year, grade, activity type or general schedule "
                "does not exist."
            ),
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": "The schedule ends before it starts.",
        },
    },
)
@inject
async def create_grade_schedule(
    study_year_code: str,
    grade_code: str,
    payload: CreateGradeScheduleRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GradeScheduleResponse:
    """Create a new grade schedule for a grade in a study year."""
    try:
        result = await mediator.send(
            CreateGradeScheduleCommand(
                study_year_code=study_year_code,
                grade_code=grade_code,
                schedule_activity_type_id=payload.schedule_activity_type_id,
                general_schedule_id=payload.general_schedule_id,
                name=payload.name,
                start_at=payload.start_at,
                end_at=payload.end_at,
                detail=payload.detail,
                is_attendance_check=payload.is_attendance_check,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except GradeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=GRADE_NOT_FOUND_DETAIL,
        ) from error
    except ScheduleActivityTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ACTIVITY_TYPE_NOT_FOUND_DETAIL,
        ) from error
    except GeneralScheduleNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=GENERAL_SCHEDULE_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
    except GradeSchedulePeriodError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=PERIOD_INVALID_DETAIL,
        ) from error

    return GradeScheduleResponse.from_view(result.item)


@router.get(
    "/study-years/{study_year_code}/grades/{grade_code}/grade-schedules/{schedule_id}",
    response_model=GradeScheduleResponse,
    operation_id="get_grade_schedule",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year, grade, schedule or activity type does not exist.",
        },
    },
)
@inject
async def get_grade_schedule(
    study_year_code: str,
    grade_code: str,
    schedule_id: uuid.UUID,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GradeScheduleResponse:
    """Return a single grade schedule for a grade in a study year."""
    try:
        result = await mediator.send(
            GetGradeScheduleQuery(
                study_year_code=study_year_code,
                grade_code=grade_code,
                schedule_id=schedule_id,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except GradeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=GRADE_NOT_FOUND_DETAIL,
        ) from error
    except GradeScheduleNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=SCHEDULE_NOT_FOUND_DETAIL,
        ) from error
    except ScheduleActivityTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ACTIVITY_TYPE_NOT_FOUND_DETAIL,
        ) from error

    return GradeScheduleResponse.from_view(result.item)


@router.put(
    "/study-years/{study_year_code}/grades/{grade_code}/grade-schedules/{schedule_id}",
    response_model=GradeScheduleResponse,
    operation_id="update_grade_schedule",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": (
                "The study year, grade, schedule, activity type or general "
                "schedule does not exist."
            ),
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": "The schedule ends before it starts.",
        },
    },
)
@inject
async def update_grade_schedule(
    study_year_code: str,
    grade_code: str,
    schedule_id: uuid.UUID,
    payload: UpdateGradeScheduleRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GradeScheduleResponse:
    """Update an existing grade schedule for a grade in a study year."""
    try:
        result = await mediator.send(
            UpdateGradeScheduleCommand(
                study_year_code=study_year_code,
                grade_code=grade_code,
                schedule_id=schedule_id,
                schedule_activity_type_id=payload.schedule_activity_type_id,
                general_schedule_id=payload.general_schedule_id,
                name=payload.name,
                start_at=payload.start_at,
                end_at=payload.end_at,
                detail=payload.detail,
                is_attendance_check=payload.is_attendance_check,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except GradeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=GRADE_NOT_FOUND_DETAIL,
        ) from error
    except GradeScheduleNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=SCHEDULE_NOT_FOUND_DETAIL,
        ) from error
    except ScheduleActivityTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ACTIVITY_TYPE_NOT_FOUND_DETAIL,
        ) from error
    except GeneralScheduleNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=GENERAL_SCHEDULE_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
    except GradeSchedulePeriodError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=PERIOD_INVALID_DETAIL,
        ) from error

    return GradeScheduleResponse.from_view(result.item)


@router.delete(
    "/study-years/{study_year_code}/grades/{grade_code}/grade-schedules/{schedule_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_grade_schedule",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year, grade or schedule does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
    },
)
@inject
async def delete_grade_schedule(
    study_year_code: str,
    grade_code: str,
    schedule_id: uuid.UUID,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> None:
    """Delete an existing grade schedule for a grade in a study year."""
    try:
        await mediator.send(
            DeleteGradeScheduleCommand(
                study_year_code=study_year_code,
                grade_code=grade_code,
                schedule_id=schedule_id,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except GradeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=GRADE_NOT_FOUND_DETAIL,
        ) from error
    except GradeScheduleNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=SCHEDULE_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
