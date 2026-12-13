"""General schedule controller."""

from typing import Annotated, Final

from application.common.auth import Session
from application.study_year.general_schedule_responses import (
    GeneralScheduleListResponse,
)
from application.study_year.queries.list_general_schedules.list_general_schedules_query import (
    ListGeneralSchedulesQuery,
)
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from domain.master_data.errors import StudyYearNotFoundError
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from admin_dashboard_api.dependencies import require_session

STUDY_YEAR_NOT_FOUND_DETAIL: Final[str] = "study_year_not_found"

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
