"""Contact type master data controller."""

from typing import Annotated, Final

from application.common.auth import Session
from application.master_data.commands.create_contact_type.create_contact_type_command import (
    CreateContactTypeCommand,
)
from application.master_data.commands.create_contact_type.create_contact_type_request import (
    CreateContactTypeRequest,
)
from application.master_data.commands.delete_contact_type.delete_contact_type_command import (
    DeleteContactTypeCommand,
)
from application.master_data.commands.restore_contact_type.restore_contact_type_command import (
    RestoreContactTypeCommand,
)
from application.master_data.commands.update_contact_type.update_contact_type_command import (
    UpdateContactTypeCommand,
)
from application.master_data.commands.update_contact_type.update_contact_type_request import (
    UpdateContactTypeRequest,
)
from application.master_data.contact_type_responses import ContactTypeResponse
from application.master_data.queries.get_contact_type.get_contact_type_query import (
    GetContactTypeQuery,
)
from application.master_data.queries.get_contact_type.get_contact_type_response import (
    ContactTypeDetailResponse,
)
from application.master_data.queries.list_contact_types.list_contact_types_query import (
    ListContactTypesQuery,
)
from application.master_data.queries.list_contact_types.list_contact_types_response import (
    ContactTypeListResponse,
)
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from domain.master_data.errors import (
    ContactTypeCodeAlreadyExistsError,
    ContactTypeCodeExistsAsSoftDeletedError,
    ContactTypeNotFoundError,
    ContactTypeSystemError,
)
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from admin_dashboard_api.dependencies import require_session

CODE_ALREADY_EXISTS_DETAIL: Final[str] = "contact_type_code_exists"
CODE_EXISTS_AS_SOFT_DELETED_DETAIL: Final[str] = (
    "contact_type_code_exists_as_soft_deleted"
)
NOT_FOUND_DETAIL: Final[str] = "contact_type_not_found"
SYSTEM_CONTACT_TYPE_DETAIL: Final[str] = "contact_type_system"

router = APIRouter(prefix="/master-data", tags=["master-data"])


class ApiErrorResponse(BaseModel):
    """Error body returned by the API."""

    detail: str
    contact_type_name: str | None = None


@router.get(
    "/contact-types",
    response_model=ContactTypeListResponse,
    operation_id="list_contact_types",
)
@inject
async def list_contact_types(
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ContactTypeListResponse:
    """Return every contact type."""
    result = await mediator.send(ListContactTypesQuery(include_inactive=True))
    return ContactTypeListResponse.from_views(result.items)


@router.get(
    "/contact-types/{contact_type_code}",
    response_model=ContactTypeDetailResponse,
    operation_id="get_contact_type",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The contact type does not exist.",
        },
    },
)
@inject
async def get_contact_type(
    contact_type_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ContactTypeDetailResponse:
    """Return a single contact type with audit metadata."""
    try:
        result = await mediator.send(
            GetContactTypeQuery(contact_type_code=contact_type_code)
        )
    except ContactTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=NOT_FOUND_DETAIL,
        ) from error

    return ContactTypeDetailResponse.from_view(result.item)


@router.post(
    "/contact-types",
    response_model=ContactTypeResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_contact_type",
    responses={
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The code is already in use.",
        },
    },
)
@inject
async def create_contact_type(
    payload: CreateContactTypeRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ContactTypeResponse | JSONResponse:
    """Create a new contact type."""
    try:
        result = await mediator.send(
            CreateContactTypeCommand(
                code=payload.code,
                name=payload.name,
                icon_name=payload.icon_name,
            )
        )
    except ContactTypeCodeAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=CODE_ALREADY_EXISTS_DETAIL,
        ) from error
    except ContactTypeCodeExistsAsSoftDeletedError as error:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": CODE_EXISTS_AS_SOFT_DELETED_DETAIL,
                "contact_type_name": error.contact_type_name,
            },
        )

    return ContactTypeResponse.from_view(result.item)


@router.put(
    "/contact-types/{contact_type_code}",
    response_model=ContactTypeResponse,
    operation_id="update_contact_type",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The contact type does not exist.",
        },
    },
)
@inject
async def update_contact_type(
    contact_type_code: str,
    payload: UpdateContactTypeRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ContactTypeResponse:
    """Update an existing contact type."""
    try:
        result = await mediator.send(
            UpdateContactTypeCommand(
                contact_type_code=contact_type_code,
                name=payload.name,
                icon_name=payload.icon_name,
            )
        )
    except ContactTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=NOT_FOUND_DETAIL,
        ) from error

    return ContactTypeResponse.from_view(result.item)


@router.delete(
    "/contact-types/{contact_type_code}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_contact_type",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The contact type does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "System contact types cannot be deleted.",
        },
    },
)
@inject
async def delete_contact_type(
    contact_type_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> None:
    """Delete an existing contact type."""
    try:
        await mediator.send(
            DeleteContactTypeCommand(contact_type_code=contact_type_code)
        )
    except ContactTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=NOT_FOUND_DETAIL,
        ) from error
    except ContactTypeSystemError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=SYSTEM_CONTACT_TYPE_DETAIL,
        ) from error


@router.post(
    "/contact-types/{contact_type_code}/restore",
    response_model=ContactTypeResponse,
    operation_id="restore_contact_type",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The deleted contact type does not exist.",
        },
    },
)
@inject
async def restore_contact_type(
    contact_type_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ContactTypeResponse:
    """Restore a soft-deleted contact type as-is."""
    try:
        result = await mediator.send(
            RestoreContactTypeCommand(contact_type_code=contact_type_code)
        )
    except ContactTypeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=NOT_FOUND_DETAIL,
        ) from error

    return ContactTypeResponse.from_view(result.item)
