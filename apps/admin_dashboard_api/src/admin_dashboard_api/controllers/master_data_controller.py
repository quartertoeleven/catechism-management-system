"""Master data controller."""

from typing import Annotated, Final

from application.common.auth import Session
from application.master_data.commands.create_schedule_activity_type.create_schedule_activity_type_command import (
    CreateScheduleActivityTypeCommand,
)
from application.master_data.commands.create_schedule_activity_type.create_schedule_activity_type_request import (
    CreateScheduleActivityTypeRequest,
)
from application.master_data.commands.create_study_year.create_study_year_command import (
    CreateStudyYearCommand,
)
from application.master_data.commands.create_study_year.create_study_year_request import (
    CreateStudyYearRequest,
)
from application.master_data.commands.delete_schedule_activity_type.delete_schedule_activity_type_command import (
    DeleteScheduleActivityTypeCommand,
)
from application.master_data.commands.delete_study_year.delete_study_year_command import (
    DeleteStudyYearCommand,
)
from application.master_data.commands.restore_schedule_activity_type.restore_schedule_activity_type_command import (
    RestoreScheduleActivityTypeCommand,
)
from application.master_data.commands.restore_study_year.restore_study_year_command import (
    RestoreStudyYearCommand,
)
from application.master_data.commands.set_study_year_current.set_study_year_current_command import (
    SetStudyYearCurrentCommand,
)
from application.master_data.commands.toggle_study_year_readonly.toggle_study_year_readonly_command import (
    ToggleStudyYearReadonlyCommand,
)
from application.master_data.commands.update_schedule_activity_type.update_schedule_activity_type_command import (
    UpdateScheduleActivityTypeCommand,
)
from application.master_data.commands.update_schedule_activity_type.update_schedule_activity_type_request import (
    UpdateScheduleActivityTypeRequest,
)
from application.master_data.commands.update_study_year.update_study_year_command import (
    UpdateStudyYearCommand,
)
from application.master_data.commands.update_study_year.update_study_year_request import (
    UpdateStudyYearRequest,
)
from application.master_data.queries.get_schedule_activity_type.get_schedule_activity_type_query import (
    GetScheduleActivityTypeQuery,
)
from application.master_data.queries.get_schedule_activity_type.get_schedule_activity_type_response import (
    ScheduleActivityTypeDetailResponse,
)
from application.master_data.queries.get_study_year.get_study_year_query import (
    GetStudyYearQuery,
)
from application.master_data.queries.get_study_year.get_study_year_response import (
    StudyYearDetailResponse,
)
from application.master_data.queries.list_schedule_activity_types.list_schedule_activity_types_query import (
    ListScheduleActivityTypesQuery,
)
from application.master_data.queries.list_schedule_activity_types.list_schedule_activity_types_response import (
    ScheduleActivityTypeListResponse,
)
from application.master_data.queries.list_study_years.list_study_years_query import (
    ListStudyYearsQuery,
)
from application.master_data.queries.list_study_years.list_study_years_response import (
    StudyYearListResponse,
)
from application.master_data.schedule_activity_type_responses import (
    ScheduleActivityTypeResponse,
)
from application.master_data.study_year_responses import StudyYearResponse
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from domain.master_data.errors import (
    ScheduleActivityTypeCodeAlreadyExistsError,
    ScheduleActivityTypeCodeExistsAsSoftDeletedError,
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeSystemError,
    StudyYearCodeAlreadyExistsError,
    StudyYearCodeExistsAsSoftDeletedError,
    StudyYearCurrentError,
    StudyYearCurrentLockError,
    StudyYearNotFoundError,
    StudyYearReadonlyError,
)
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from admin_dashboard_api.dependencies import require_session

CODE_ALREADY_EXISTS_DETAIL: Final[str] = "schedule_activity_type_code_exists"
CODE_EXISTS_AS_SOFT_DELETED_DETAIL: Final[str] = (
    "schedule_activity_type_code_exists_as_soft_deleted"
)
NOT_FOUND_DETAIL: Final[str] = "schedule_activity_type_not_found"
SYSTEM_ACTIVITY_TYPE_DETAIL: Final[str] = "schedule_activity_type_system"
STUDY_YEAR_CODE_ALREADY_EXISTS_DETAIL: Final[str] = "study_year_code_exists"
STUDY_YEAR_CODE_EXISTS_AS_SOFT_DELETED_DETAIL: Final[str] = (
    "study_year_code_exists_as_soft_deleted"
)
STUDY_YEAR_NOT_FOUND_DETAIL: Final[str] = "study_year_not_found"
STUDY_YEAR_READONLY_DETAIL: Final[str] = "study_year_readonly"
STUDY_YEAR_CURRENT_DETAIL: Final[str] = "study_year_current"

router = APIRouter(prefix="/master-data", tags=["master-data"])


class ApiErrorResponse(BaseModel):
    """Error body returned by the API."""

    detail: str
    activity_type_name: str | None = None
    study_year_name: str | None = None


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
    "/schedule-activity-types/{activity_type_code}",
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
    activity_type_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ScheduleActivityTypeDetailResponse:
    """Return a single schedule activity type with audit metadata."""
    try:
        result = await mediator.send(
            GetScheduleActivityTypeQuery(activity_type_code=activity_type_code)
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
) -> ScheduleActivityTypeResponse | JSONResponse:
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
    except ScheduleActivityTypeCodeExistsAsSoftDeletedError as error:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": CODE_EXISTS_AS_SOFT_DELETED_DETAIL,
                "activity_type_name": error.activity_type_name,
            },
        )

    return ScheduleActivityTypeResponse.from_view(result.item)


@router.put(
    "/schedule-activity-types/{activity_type_code}",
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
    activity_type_code: str,
    payload: UpdateScheduleActivityTypeRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ScheduleActivityTypeResponse:
    """Update an existing schedule activity type."""
    try:
        result = await mediator.send(
            UpdateScheduleActivityTypeCommand(
                activity_type_code=activity_type_code,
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
    "/schedule-activity-types/{activity_type_code}",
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
    activity_type_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> None:
    """Delete an existing schedule activity type."""
    try:
        await mediator.send(
            DeleteScheduleActivityTypeCommand(activity_type_code=activity_type_code)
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


@router.post(
    "/schedule-activity-types/{activity_type_code}/restore",
    response_model=ScheduleActivityTypeResponse,
    operation_id="restore_schedule_activity_type",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The deleted activity type does not exist.",
        },
    },
)
@inject
async def restore_schedule_activity_type(
    activity_type_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ScheduleActivityTypeResponse:
    """Restore a soft-deleted schedule activity type as-is."""
    try:
        result = await mediator.send(
            RestoreScheduleActivityTypeCommand(
                activity_type_code=activity_type_code,
            )
        )
    except ScheduleActivityTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=NOT_FOUND_DETAIL,
        ) from error

    return ScheduleActivityTypeResponse.from_view(result.item)


@router.get(
    "/study-years",
    response_model=StudyYearListResponse,
    operation_id="list_study_years",
)
@inject
async def list_study_years(
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudyYearListResponse:
    """Return every study year."""
    result = await mediator.send(ListStudyYearsQuery(include_inactive=True))
    return StudyYearListResponse.from_views(result.items)


@router.get(
    "/study-years/{study_year_code}",
    response_model=StudyYearDetailResponse,
    operation_id="get_study_year",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year does not exist.",
        },
    },
)
@inject
async def get_study_year(
    study_year_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudyYearDetailResponse:
    """Return a single study year with audit metadata."""
    try:
        result = await mediator.send(GetStudyYearQuery(study_year_code=study_year_code))
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error

    return StudyYearDetailResponse.from_view(result.item)


@router.post(
    "/study-years",
    response_model=StudyYearResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_study_year",
    responses={
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The code is already in use.",
        },
    },
)
@inject
async def create_study_year(
    payload: CreateStudyYearRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudyYearResponse | JSONResponse:
    """Create a new study year."""
    try:
        result = await mediator.send(
            CreateStudyYearCommand(
                code=payload.code,
                name=payload.name,
            )
        )
    except StudyYearCodeAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_CODE_ALREADY_EXISTS_DETAIL,
        ) from error
    except StudyYearCodeExistsAsSoftDeletedError as error:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": STUDY_YEAR_CODE_EXISTS_AS_SOFT_DELETED_DETAIL,
                "study_year_name": error.study_year_name,
            },
        )

    return StudyYearResponse.from_view(result.item)


@router.put(
    "/study-years/{study_year_code}",
    response_model=StudyYearResponse,
    operation_id="update_study_year",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year does not exist.",
        },
    },
)
@inject
async def update_study_year(
    study_year_code: str,
    payload: UpdateStudyYearRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudyYearResponse:
    """Update an existing study year."""
    try:
        result = await mediator.send(
            UpdateStudyYearCommand(
                study_year_code=study_year_code,
                name=payload.name,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error

    return StudyYearResponse.from_view(result.item)


@router.delete(
    "/study-years/{study_year_code}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_study_year",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only or current.",
        },
    },
)
@inject
async def delete_study_year(
    study_year_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> None:
    """Delete an existing study year."""
    try:
        await mediator.send(DeleteStudyYearCommand(study_year_code=study_year_code))
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
    except StudyYearCurrentError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_CURRENT_DETAIL,
        ) from error


@router.put(
    "/study-years/{study_year_code}/current",
    response_model=StudyYearResponse,
    operation_id="set_study_year_current",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
    },
)
@inject
async def set_study_year_current(
    study_year_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudyYearResponse:
    """Set an existing study year as the current year."""
    try:
        result = await mediator.send(
            SetStudyYearCurrentCommand(study_year_code=study_year_code)
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error

    return StudyYearResponse.from_view(result.item)


@router.post(
    "/study-years/{study_year_code}/toggle-readonly",
    response_model=StudyYearResponse,
    operation_id="toggle_study_year_readonly",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The current study year cannot be locked.",
        },
    },
)
@inject
async def toggle_study_year_readonly(
    study_year_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudyYearResponse:
    """Toggle the read-only flag of an existing study year."""
    try:
        result = await mediator.send(
            ToggleStudyYearReadonlyCommand(study_year_code=study_year_code)
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearCurrentLockError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_CURRENT_DETAIL,
        ) from error

    return StudyYearResponse.from_view(result.item)


@router.post(
    "/study-years/{study_year_code}/restore",
    response_model=StudyYearResponse,
    operation_id="restore_study_year",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The deleted study year does not exist.",
        },
    },
)
@inject
async def restore_study_year(
    study_year_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudyYearResponse:
    """Restore a soft-deleted study year as-is."""
    try:
        result = await mediator.send(
            RestoreStudyYearCommand(study_year_code=study_year_code)
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error

    return StudyYearResponse.from_view(result.item)
