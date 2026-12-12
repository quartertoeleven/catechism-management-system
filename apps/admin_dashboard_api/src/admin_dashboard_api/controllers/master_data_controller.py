"""Master data controller."""

import uuid
from typing import Annotated, Final

from application.common.auth import Session
from application.master_data.commands.create_schedule_activity_type.create_schedule_activity_type_command import (
    CreateScheduleActivityTypeCommand,
)
from application.master_data.commands.create_schedule_activity_type.create_schedule_activity_type_request import (
    CreateScheduleActivityTypeRequest,
)
from application.master_data.commands.delete_schedule_activity_type.delete_schedule_activity_type_command import (
    DeleteScheduleActivityTypeCommand,
)
from application.master_data.commands.update_schedule_activity_type.update_schedule_activity_type_command import (
    UpdateScheduleActivityTypeCommand,
)
from application.master_data.commands.update_schedule_activity_type.update_schedule_activity_type_request import (
    UpdateScheduleActivityTypeRequest,
)
from application.master_data.queries.get_schedule_activity_type.get_schedule_activity_type_query import (
    GetScheduleActivityTypeQuery,
)
from application.master_data.queries.get_schedule_activity_type.get_schedule_activity_type_response import (
    ScheduleActivityTypeDetailResponse,
)
from application.master_data.queries.list_schedule_activity_types.list_schedule_activity_types_query import (
    ListScheduleActivityTypesQuery,
)
from application.master_data.queries.list_schedule_activity_types.list_schedule_activity_types_response import (
    ScheduleActivityTypeListResponse,
)
from application.master_data.schedule_activity_type_responses import (
    ScheduleActivityTypeResponse,
)
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from domain.master_data.errors import (
    ScheduleActivityTypeCodeAlreadyExistsError,
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeSystemError,
)
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from admin_dashboard_api.dependencies import require_session

CODE_ALREADY_EXISTS_DETAIL: Final[str] = "schedule_activity_type_code_exists"
NOT_FOUND_DETAIL: Final[str] = "schedule_activity_type_not_found"
SYSTEM_ACTIVITY_TYPE_DETAIL: Final[str] = "schedule_activity_type_system"

router = APIRouter(prefix="/master-data", tags=["master-data"])


class ApiErrorResponse(BaseModel):
    """Error body returned by the API."""

    detail: str


@router.get(
    "/schedule-activity-types",
    response_model=ScheduleActivityTypeListResponse,
    operation_id="list_schedule_activity_types",
)
@inject
async def list_schedule_activity_types(
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ScheduleActivityTypeListResponse:
    """Return every schedule activity type."""
    result = await mediator.send(ListScheduleActivityTypesQuery(include_inactive=True))
    return ScheduleActivityTypeListResponse.from_views(result.items)


@router.get(
    "/schedule-activity-types/{activity_type_id}",
    response_model=ScheduleActivityTypeDetailResponse,
    operation_id="get_schedule_activity_type",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The activity type does not exist.",
        },
    },
)
@inject
async def get_schedule_activity_type(
    activity_type_id: uuid.UUID,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ScheduleActivityTypeDetailResponse:
    """Return a single schedule activity type with audit metadata."""
    try:
        result = await mediator.send(
            GetScheduleActivityTypeQuery(activity_type_id=activity_type_id)
        )
    except ScheduleActivityTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=NOT_FOUND_DETAIL,
        ) from error

    return ScheduleActivityTypeDetailResponse.from_view(result.item)


@router.post(
    "/schedule-activity-types",
    response_model=ScheduleActivityTypeResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_schedule_activity_type",
    responses={
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The code is already in use.",
        },
    },
)
@inject
async def create_schedule_activity_type(
    payload: CreateScheduleActivityTypeRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ScheduleActivityTypeResponse:
    """Create a new schedule activity type."""
    try:
        result = await mediator.send(
            CreateScheduleActivityTypeCommand(
                code=payload.code,
                name=payload.name,
                color=payload.color,
            )
        )
    except ScheduleActivityTypeCodeAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=CODE_ALREADY_EXISTS_DETAIL,
        ) from error

    return ScheduleActivityTypeResponse.from_view(result.item)


@router.put(
    "/schedule-activity-types/{activity_type_id}",
    response_model=ScheduleActivityTypeResponse,
    operation_id="update_schedule_activity_type",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The activity type does not exist.",
        },
    },
)
@inject
async def update_schedule_activity_type(
    activity_type_id: uuid.UUID,
    payload: UpdateScheduleActivityTypeRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ScheduleActivityTypeResponse:
    """Update an existing schedule activity type."""
    try:
        result = await mediator.send(
            UpdateScheduleActivityTypeCommand(
                activity_type_id=activity_type_id,
                name=payload.name,
                color=payload.color,
            )
        )
    except ScheduleActivityTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=NOT_FOUND_DETAIL,
        ) from error

    return ScheduleActivityTypeResponse.from_view(result.item)


@router.delete(
    "/schedule-activity-types/{activity_type_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_schedule_activity_type",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The activity type does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "System activity types cannot be deleted.",
        },
    },
)
@inject
async def delete_schedule_activity_type(
    activity_type_id: uuid.UUID,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> None:
    """Delete an existing schedule activity type."""
    try:
        await mediator.send(
            DeleteScheduleActivityTypeCommand(activity_type_id=activity_type_id)
        )
    except ScheduleActivityTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=NOT_FOUND_DETAIL,
        ) from error
    except ScheduleActivityTypeSystemError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=SYSTEM_ACTIVITY_TYPE_DETAIL,
        ) from error
