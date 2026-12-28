"""General schedule controller."""

import uuid
from typing import Annotated, Final

from application.common.auth import Session
from application.study_year.commands.create_general_schedule.create_general_schedule_command import (
    CreateGeneralScheduleCommand,
)
from application.study_year.commands.create_general_schedule.create_general_schedule_request import (
    CreateGeneralScheduleRequest,
)
from application.study_year.commands.delete_general_schedule.delete_general_schedule_command import (
    DeleteGeneralScheduleCommand,
)
from application.study_year.commands.update_general_schedule.update_general_schedule_command import (
    UpdateGeneralScheduleCommand,
)
from application.study_year.commands.update_general_schedule.update_general_schedule_request import (
    UpdateGeneralScheduleRequest,
)
from application.study_year.general_schedule_responses import (
    GeneralScheduleListResponse,
    GeneralScheduleResponse,
)
from application.study_year.queries.get_general_schedule.get_general_schedule_query import (
    GetGeneralScheduleQuery,
)
from application.study_year.queries.list_general_schedules.list_general_schedules_query import (
    ListGeneralSchedulesQuery,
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
    GeneralSchedulePeriodError,
)
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from admin_dashboard_api.dependencies import require_session

STUDY_YEAR_NOT_FOUND_DETAIL: Final[str] = "study_year_not_found"
ACTIVITY_TYPE_NOT_FOUND_DETAIL: Final[str] = "schedule_activity_type_not_found"
STUDY_YEAR_READONLY_DETAIL: Final[str] = "study_year_readonly"
PERIOD_INVALID_DETAIL: Final[str] = "general_schedule_period_invalid"
SCHEDULE_NOT_FOUND_DETAIL: Final[str] = "general_schedule_not_found"

router = APIRouter(tags=["general-schedules"])


class ApiErrorResponse(BaseModel):
    """Error body returned by the API."""

    detail: str


@router.get(
    "/study-years/{study_year_code}/general-schedules",
    response_model=GeneralScheduleListResponse,
    operation_id="list_general_schedules",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year does not exist.",
        },
    },
)
@inject
async def list_general_schedules(
    study_year_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GeneralScheduleListResponse:
    """Return every general schedule in a study year."""
    try:
        result = await mediator.send(
            ListGeneralSchedulesQuery(study_year_code=study_year_code)
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error

    return GeneralScheduleListResponse.from_views(
        result.study_year,
        result.items,
    )


@router.post(
    "/study-years/{study_year_code}/general-schedules",
    response_model=GeneralScheduleResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_general_schedule",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year or activity type does not exist.",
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
async def create_general_schedule(
    study_year_code: str,
    payload: CreateGeneralScheduleRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GeneralScheduleResponse:
    """Create a new general schedule in a study year."""
    try:
        result = await mediator.send(
            CreateGeneralScheduleCommand(
                study_year_code=study_year_code,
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
    except GeneralSchedulePeriodError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=PERIOD_INVALID_DETAIL,
        ) from error

    return GeneralScheduleResponse.from_view(result.item)


@router.get(
    "/study-years/{study_year_code}/general-schedules/{schedule_id}",
    response_model=GeneralScheduleResponse,
    operation_id="get_general_schedule",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year or schedule does not exist.",
        },
    },
)
@inject
async def get_general_schedule(
    study_year_code: str,
    schedule_id: uuid.UUID,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GeneralScheduleResponse:
    """Return a single general schedule in a study year."""
    try:
        result = await mediator.send(
            GetGeneralScheduleQuery(
                study_year_code=study_year_code,
                schedule_id=schedule_id,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except GeneralScheduleNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=SCHEDULE_NOT_FOUND_DETAIL,
        ) from error
    except ScheduleActivityTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ACTIVITY_TYPE_NOT_FOUND_DETAIL,
        ) from error

    return GeneralScheduleResponse.from_view(result.item)


@router.put(
    "/study-years/{study_year_code}/general-schedules/{schedule_id}",
    response_model=GeneralScheduleResponse,
    operation_id="update_general_schedule",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year, schedule or activity type does not exist.",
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
async def update_general_schedule(
    study_year_code: str,
    schedule_id: uuid.UUID,
    payload: UpdateGeneralScheduleRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GeneralScheduleResponse:
    """Update an existing general schedule in a study year."""
    try:
        result = await mediator.send(
            UpdateGeneralScheduleCommand(
                study_year_code=study_year_code,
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
    except GeneralScheduleNotFoundError as error:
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
    except GeneralSchedulePeriodError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=PERIOD_INVALID_DETAIL,
        ) from error

    return GeneralScheduleResponse.from_view(result.item)


@router.delete(
    "/study-years/{study_year_code}/general-schedules/{schedule_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_general_schedule",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year or schedule does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
    },
)
@inject
async def delete_general_schedule(
    study_year_code: str,
    schedule_id: uuid.UUID,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> None:
    """Delete an existing general schedule in a study year."""
    try:
        await mediator.send(
            DeleteGeneralScheduleCommand(
                study_year_code=study_year_code,
                schedule_id=schedule_id,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except GeneralScheduleNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=SCHEDULE_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
