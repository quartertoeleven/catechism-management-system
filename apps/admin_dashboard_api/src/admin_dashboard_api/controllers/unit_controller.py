"""Unit controller."""

import uuid
from typing import Annotated, Final

from application.common.auth import Session
from application.study_year.commands.create_unit.create_unit_command import (
    CreateUnitCommand,
)
from application.study_year.commands.create_unit.create_unit_request import (
    CreateUnitRequest,
)
from application.study_year.commands.delete_unit.delete_unit_command import (
    DeleteUnitCommand,
)
from application.study_year.commands.restore_unit.restore_unit_command import (
    RestoreUnitCommand,
)
from application.study_year.commands.restore_unit.restore_unit_request import (
    RestoreUnitRequest,
)
from application.study_year.commands.set_catechist_units.set_catechist_units_command import (
    SetCatechistUnitsCommand,
)
from application.study_year.commands.set_catechist_units.set_catechist_units_request import (
    SetCatechistUnitsRequest,
)
from application.study_year.commands.update_unit.update_unit_command import (
    UpdateUnitCommand,
)
from application.study_year.commands.update_unit.update_unit_request import (
    UpdateUnitRequest,
)
from application.study_year.queries.list_unit_options.list_unit_options_query import (
    ListUnitOptionsQuery,
)
from application.study_year.queries.list_units.list_units_query import (
    ListUnitsQuery,
)
from application.study_year.unit_responses import (
    UnitListResponse,
    UnitOptionListResponse,
    UnitResponse,
)
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from domain.directory.errors import (
    CatechistInactiveError,
    CatechistNotFoundError,
)
from domain.master_data.errors import (
    StudyYearNotFoundError,
    StudyYearReadonlyError,
)
from domain.study_year.errors import (
    UnitCatechistNotFoundError,
    UnitCodeAlreadyExistsError,
    UnitCodeExistsAsSoftDeletedError,
    UnitCodeTooLongError,
    UnitGradeNotFoundError,
    UnitNotFoundError,
)
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from admin_dashboard_api.dependencies import require_session

STUDY_YEAR_NOT_FOUND_DETAIL: Final[str] = "study_year_not_found"
STUDY_YEAR_READONLY_DETAIL: Final[str] = "study_year_readonly"
UNIT_NOT_FOUND_DETAIL: Final[str] = "unit_not_found"
UNIT_GRADE_NOT_FOUND_DETAIL: Final[str] = "unit_grade_not_found"
UNIT_CODE_EXISTS_DETAIL: Final[str] = "unit_code_exists"
UNIT_CODE_EXISTS_AS_SOFT_DELETED_DETAIL: Final[str] = "unit_code_exists_as_soft_deleted"
UNIT_CODE_TOO_LONG_DETAIL: Final[str] = "unit_code_too_long"
UNIT_CATECHIST_NOT_FOUND_DETAIL: Final[str] = "unit_catechist_not_found"
CATECHIST_NOT_FOUND_DETAIL: Final[str] = "catechist_not_found"
CATECHIST_INACTIVE_DETAIL: Final[str] = "catechist_inactive"

router = APIRouter(tags=["units"])


class ApiErrorResponse(BaseModel):
    """Error body returned by the API."""

    detail: str
    unit_name: str | None = None


@router.get(
    "/study-years/{study_year_code}/units",
    response_model=UnitListResponse,
    operation_id="list_units",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year or grade does not exist.",
        },
    },
)
@inject
async def list_units(
    study_year_code: str,
    grade_code: Annotated[str, Query()],
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> UnitListResponse:
    """Return every unit in a grade."""
    try:
        result = await mediator.send(
            ListUnitsQuery(
                study_year_code=study_year_code,
                grade_code=grade_code,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except UnitGradeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UNIT_GRADE_NOT_FOUND_DETAIL,
        ) from error

    return UnitListResponse.from_views(
        result.study_year,
        result.grade,
        result.items,
    )


@router.get(
    "/study-years/{study_year_code}/unit-options",
    response_model=UnitOptionListResponse,
    operation_id="list_unit_options",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year does not exist.",
        },
    },
)
@inject
async def list_unit_options(
    study_year_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> UnitOptionListResponse:
    """Return active unit options in a study year."""
    try:
        result = await mediator.send(
            ListUnitOptionsQuery(study_year_code=study_year_code)
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error

    return UnitOptionListResponse.from_views(
        result.study_year,
        result.items,
    )


@router.put(
    "/study-years/{study_year_code}/catechists/{catechist_id}/units",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="set_catechist_units",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": (
                "The study year, catechist or one of the units does not exist."
            ),
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only or catechist is inactive.",
        },
    },
)
@inject
async def set_catechist_units(
    study_year_code: str,
    catechist_id: uuid.UUID,
    payload: SetCatechistUnitsRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> None:
    """Replace a catechist's assignments in active study year units."""
    try:
        await mediator.send(
            SetCatechistUnitsCommand(
                study_year_code=study_year_code,
                catechist_id=catechist_id,
                unit_ids=payload.unit_ids,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except CatechistNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CATECHIST_NOT_FOUND_DETAIL,
        ) from error
    except UnitNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UNIT_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
    except CatechistInactiveError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=CATECHIST_INACTIVE_DETAIL,
        ) from error


@router.post(
    "/study-years/{study_year_code}/units",
    response_model=UnitResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_unit",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "Study year, grade or catechist does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": (
                "Code in use, soft-deleted code conflict, or study year read-only."
            ),
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": "Composed unit code too long.",
        },
    },
)
@inject
async def create_unit(
    study_year_code: str,
    payload: CreateUnitRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> UnitResponse | JSONResponse:
    """Create a new unit under a grade."""
    try:
        result = await mediator.send(
            CreateUnitCommand(
                study_year_code=study_year_code,
                grade_code=payload.grade_code,
                code=payload.code,
                name=payload.name,
                catechist_ids=payload.catechist_ids,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except UnitGradeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UNIT_GRADE_NOT_FOUND_DETAIL,
        ) from error
    except UnitCatechistNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UNIT_CATECHIST_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
    except UnitCodeAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=UNIT_CODE_EXISTS_DETAIL,
        ) from error
    except UnitCodeExistsAsSoftDeletedError as error:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": UNIT_CODE_EXISTS_AS_SOFT_DELETED_DETAIL,
                "unit_name": error.unit_name,
            },
        )
    except UnitCodeTooLongError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=UNIT_CODE_TOO_LONG_DETAIL,
        ) from error

    return UnitResponse.from_view(result.item)


@router.put(
    "/study-years/{study_year_code}/units/{unit_code}",
    response_model=UnitResponse,
    operation_id="update_unit",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "Study year, grade, unit or catechist missing.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "Study year read-only.",
        },
    },
)
@inject
async def update_unit(
    study_year_code: str,
    unit_code: str,
    payload: UpdateUnitRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> UnitResponse:
    """Update a unit and replace its catechist assignments."""
    try:
        result = await mediator.send(
            UpdateUnitCommand(
                study_year_code=study_year_code,
                grade_code=payload.grade_code,
                unit_code=unit_code,
                name=payload.name,
                catechist_ids=payload.catechist_ids,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except UnitGradeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UNIT_GRADE_NOT_FOUND_DETAIL,
        ) from error
    except UnitNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UNIT_NOT_FOUND_DETAIL,
        ) from error
    except UnitCatechistNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UNIT_CATECHIST_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error

    return UnitResponse.from_view(result.item)


@router.post(
    "/study-years/{study_year_code}/units/{unit_code}/restore",
    response_model=UnitResponse,
    operation_id="restore_unit",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year, grade or deleted unit does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
    },
)
@inject
async def restore_unit(
    study_year_code: str,
    unit_code: str,
    payload: RestoreUnitRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> UnitResponse:
    """Restore a soft-deleted unit as-is."""
    try:
        result = await mediator.send(
            RestoreUnitCommand(
                study_year_code=study_year_code,
                grade_code=payload.grade_code,
                unit_code=unit_code,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except UnitGradeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UNIT_GRADE_NOT_FOUND_DETAIL,
        ) from error
    except UnitNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UNIT_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error

    return UnitResponse.from_view(result.item)


@router.delete(
    "/study-years/{study_year_code}/units/{unit_code}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_unit",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year or unit does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
    },
)
@inject
async def delete_unit(
    study_year_code: str,
    unit_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> None:
    """Soft-delete a unit."""
    try:
        await mediator.send(
            DeleteUnitCommand(
                study_year_code=study_year_code,
                unit_code=unit_code,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except UnitNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UNIT_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
