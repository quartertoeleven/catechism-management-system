"""Catechist controller."""

from typing import Annotated

from application.common.auth import Session
from application.directory.queries.list_catechists.list_catechists_query import (
    ListCatechistsQuery,
)
from application.directory.queries.list_catechists.list_catechists_response import (
    CatechistListResponse,
)
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends

from admin_dashboard_api.dependencies import require_session

router = APIRouter(tags=["catechists"])


@router.get(
    "/catechists",
    response_model=CatechistListResponse,
    operation_id="list_catechists",
)
@inject
async def list_catechists(
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> CatechistListResponse:
    """Return every active catechist."""
    result = await mediator.send(ListCatechistsQuery(include_inactive=False))
    return CatechistListResponse.from_views(result.items)
