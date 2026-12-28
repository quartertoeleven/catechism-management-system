"""Grade controller."""

from typing import Annotated, Final

from application.common.auth import Session
from application.study_year.commands.create_grade.create_grade_command import (
    CreateGradeCommand,
)
from application.study_year.commands.create_grade.create_grade_request import (
    CreateGradeRequest,
)
from application.study_year.commands.delete_grade.delete_grade_command import (
    DeleteGradeCommand,
)
from application.study_year.commands.restore_grade.restore_grade_command import (
    RestoreGradeCommand,
)
from application.study_year.commands.update_grade.update_grade_command import (
    UpdateGradeCommand,
)
from application.study_year.commands.update_grade.update_grade_request import (
    UpdateGradeRequest,
)
from application.study_year.grade_responses import (
    GradeListResponse,
    GradeResponse,
)
from application.study_year.queries.list_grades.list_grades_query import (
    ListGradesQuery,
)
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from domain.master_data.errors import (
    StudyYearNotFoundError,
    StudyYearReadonlyError,
)
from domain.study_year.errors import (
    GradeCatechistNotFoundError,
    GradeCodeAlreadyExistsError,
    GradeCodeExistsAsSoftDeletedError,
    GradeCodeTooLongError,
    GradeNotFoundError,
)
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from admin_dashboard_api.dependencies import require_session

STUDY_YEAR_NOT_FOUND_DETAIL: Final[str] = "study_year_not_found"
STUDY_YEAR_READONLY_DETAIL: Final[str] = "study_year_readonly"
GRADE_NOT_FOUND_DETAIL: Final[str] = "grade_not_found"
GRADE_CODE_EXISTS_DETAIL: Final[str] = "grade_code_exists"
GRADE_CODE_EXISTS_AS_SOFT_DELETED_DETAIL: Final[str] = (
    "grade_code_exists_as_soft_deleted"
)
GRADE_CODE_TOO_LONG_DETAIL: Final[str] = "grade_code_too_long"
GRADE_CATECHIST_NOT_FOUND_DETAIL: Final[str] = "grade_catechist_not_found"

router = APIRouter(tags=["grades"])


class ApiErrorResponse(BaseModel):
    """Error body returned by the API."""

    detail: str
    grade_name: str | None = None


@router.get(
    "/study-years/{study_year_code}/grades",
    response_model=GradeListResponse,
    operation_id="list_grades",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year does not exist.",
        },
    },
)
@inject
async def list_grades(
    study_year_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GradeListResponse:
    """Return every grade in a study year."""
    try:
        result = await mediator.send(ListGradesQuery(study_year_code=study_year_code))
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error

    return GradeListResponse.from_views(result.study_year, result.items)


@router.post(
    "/study-years/{study_year_code}/grades",
    response_model=GradeResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_grade",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year or catechist does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The code is already in use or the study year is read-only.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": "The composed grade code is too long.",
        },
    },
)
@inject
async def create_grade(
    study_year_code: str,
    payload: CreateGradeRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GradeResponse | JSONResponse:
    """Create a new grade in a study year."""
    try:
        result = await mediator.send(
            CreateGradeCommand(
                study_year_code=study_year_code,
                code=payload.code,
                name=payload.name,
                leader_catechist_id=payload.leader_catechist_id,
                vice_leader_catechist_id=payload.vice_leader_catechist_id,
                secretary_catechist_id=payload.secretary_catechist_id,
                treasurer_catechist_id=payload.treasurer_catechist_id,
            )
        )
    except StudyYearNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDY_YEAR_NOT_FOUND_DETAIL,
        ) from error
    except GradeCatechistNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=GRADE_CATECHIST_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
    except GradeCodeAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=GRADE_CODE_EXISTS_DETAIL,
        ) from error
    except GradeCodeExistsAsSoftDeletedError as error:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": GRADE_CODE_EXISTS_AS_SOFT_DELETED_DETAIL,
                "grade_name": error.grade_name,
            },
        )
    except GradeCodeTooLongError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=GRADE_CODE_TOO_LONG_DETAIL,
        ) from error

    return GradeResponse.from_view(result.item)


@router.put(
    "/study-years/{study_year_code}/grades/{grade_code}",
    response_model=GradeResponse,
    operation_id="update_grade",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year, grade or catechist does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
    },
)
@inject
async def update_grade(
    study_year_code: str,
    grade_code: str,
    payload: UpdateGradeRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GradeResponse:
    """Update an existing grade in a study year."""
    try:
        result = await mediator.send(
            UpdateGradeCommand(
                study_year_code=study_year_code,
                grade_code=grade_code,
                name=payload.name,
                leader_catechist_id=payload.leader_catechist_id,
                vice_leader_catechist_id=payload.vice_leader_catechist_id,
                secretary_catechist_id=payload.secretary_catechist_id,
                treasurer_catechist_id=payload.treasurer_catechist_id,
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
    except GradeCatechistNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=GRADE_CATECHIST_NOT_FOUND_DETAIL,
        ) from error
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error

    return GradeResponse.from_view(result.item)


@router.post(
    "/study-years/{study_year_code}/grades/{grade_code}/restore",
    response_model=GradeResponse,
    operation_id="restore_grade",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year or deleted grade does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
    },
)
@inject
async def restore_grade(
    study_year_code: str,
    grade_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> GradeResponse:
    """Restore a soft-deleted grade as-is."""
    try:
        result = await mediator.send(
            RestoreGradeCommand(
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
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error

    return GradeResponse.from_view(result.item)


@router.delete(
    "/study-years/{study_year_code}/grades/{grade_code}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_grade",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The study year or grade does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The study year is read-only.",
        },
    },
)
@inject
async def delete_grade(
    study_year_code: str,
    grade_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> None:
    """Delete an existing grade in a study year."""
    try:
        await mediator.send(
            DeleteGradeCommand(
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
    except StudyYearReadonlyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=STUDY_YEAR_READONLY_DETAIL,
        ) from error
