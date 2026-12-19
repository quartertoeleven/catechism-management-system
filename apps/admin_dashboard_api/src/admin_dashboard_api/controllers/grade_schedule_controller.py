"""Grade schedule controller."""

import uuid
from typing import Annotated, Final

from application.common.auth import Session
from application.study_year.commands.create_grade_schedule.create_grade_schedule_command import (
    CreateGradeScheduleCommand,
)
from application.study_year.commands.create_grade_schedule.create_grade_schedule_request import (
    CreateGradeScheduleRequest,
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
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from domain.master_data.errors import (
    ScheduleActivityTypeNotFoundError,
    StudyYearNotFoundError,
    StudyYearReadonlyError,
)
from domain.study_year.errors import (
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

router = APIRouter(tags=["grade-schedules"])


class ApiErrorResponse(BaseModel):
    """Error body returned by the API."""

    detail: str


@router.get(
    "/study-years/{study_year_code}/grades/{grade_id}/grade-schedules",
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
    grade_id: uuid.UUID,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GradeScheduleListResponse:
    """Return every grade schedule for a grade in a study year."""
    try:
        result = await mediator.send(
            ListGradeSchedulesQuery(
                study_year_code=study_year_code,
                grade_id=grade_id,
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
    "/study-years/{study_year_code}/grades/{grade_id}/grade-schedules",
    response_model=GradeScheduleResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_grade_schedule",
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
            "description": "The schedule ends before it starts.",
        },
    },
)
@inject
async def create_grade_schedule(
    study_year_code: str,
    grade_id: uuid.UUID,
    payload: CreateGradeScheduleRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GradeScheduleResponse:
    """Create a new grade schedule for a grade in a study year."""
    try:
        result = await mediator.send(
            CreateGradeScheduleCommand(
                study_year_code=study_year_code,
                grade_id=grade_id,
                schedule_activity_type_id=payload.schedule_activity_type_id,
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
    "/study-years/{study_year_code}/grades/{grade_id}/grade-schedules/{schedule_id}",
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
    grade_id: uuid.UUID,
    schedule_id: uuid.UUID,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GradeScheduleResponse:
    """Return a single grade schedule for a grade in a study year."""
    try:
        result = await mediator.send(
            GetGradeScheduleQuery(
                study_year_code=study_year_code,
                grade_id=grade_id,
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
    "/study-years/{study_year_code}/grades/{grade_id}/grade-schedules/{schedule_id}",
    response_model=GradeScheduleResponse,
    operation_id="update_grade_schedule",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year, grade, schedule or activity type does not exist.",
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
    grade_id: uuid.UUID,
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
                grade_id=grade_id,
                schedule_id=schedule_id,
                schedule_activity_type_id=payload.schedule_activity_type_id,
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
