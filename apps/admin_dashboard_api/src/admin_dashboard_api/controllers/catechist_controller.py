"""Catechist controller."""

import uuid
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
from fastapi import APIRouter, Depends, Query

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
    query: Annotated[str | None, Query()] = None,
    ids: Annotated[list[uuid.UUID] | None, Query()] = None,
    include_inactive: Annotated[bool, Query()] = False,
) -> CatechistListResponse:
    """Return catechists matching the supplied filters."""
    result = await mediator.send(
        ListCatechistsQuery(
            include_inactive=include_inactive,
            query=query,
            ids=ids,
        )
    )
    return CatechistListResponse.from_views(result.items)
