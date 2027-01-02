"""Parent guardian and relation controller."""

import uuid
from typing import Annotated, Final

from application.common.auth import Session
from application.directory.commands.update_parent_guardian_profile.update_parent_guardian_profile_command import (
    ParentGuardianProfileUpdate,
    UpdateParentGuardianProfileCommand,
)
from application.directory.contact_entries import ContactEntry
from application.directory.queries.list_parent_guardian_relations.list_parent_guardian_relations_query import (
    ListParentGuardianRelationsQuery,
)
from application.directory.queries.list_parent_guardian_students.list_parent_guardian_students_query import (
    ListParentGuardianStudentsQuery,
)
from application.directory.queries.list_parent_guardians.list_parent_guardians_query import (
    DEFAULT_PARENT_GUARDIAN_PAGE,
    DEFAULT_PARENT_GUARDIAN_PAGE_SIZE,
    MAX_PARENT_GUARDIAN_PAGE_SIZE,
    MIN_PARENT_GUARDIAN_PAGE_SIZE,
    ListParentGuardiansQuery,
)
from application.directory.student_profile_fields import (
    UpdateParentGuardianProfileRequest,
)
from application.directory.student_responses import (
    ParentGuardianListResponse,
    ParentGuardianRelationListResponse,
    ParentGuardianResponse,
    ParentGuardianStudentListResponse,
)
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from domain.directory.errors import (
    ContactTypeUnavailableError,
    DuplicateContactError,
    InvalidContactPrimaryError,
    ParentGuardianContactNotFoundError,
    ParentGuardianNotFoundError,
)
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel

from admin_dashboard_api.dependencies import require_session

PARENT_GUARDIAN_NOT_FOUND_DETAIL: Final[str] = "parent_guardian_not_found"
PARENT_GUARDIAN_CONTACT_NOT_FOUND_DETAIL: Final[str] = (
    "parent_guardian_contact_not_found"
)
INVALID_CONTACT_PRIMARY_DETAIL: Final[str] = "invalid_contact_primary"
DUPLICATE_CONTACT_DETAIL: Final[str] = "duplicate_contact"
CONTACT_TYPE_UNAVAILABLE_DETAIL: Final[str] = "contact_type_unavailable"

router = APIRouter(tags=["parent-guardians"])


class ApiErrorResponse(BaseModel):
    """Error body returned by the API."""

    detail: str


@router.get(
    "/parent-guardians",
    response_model=ParentGuardianListResponse,
    operation_id="list_parent_guardians",
)
@inject
async def list_parent_guardians(
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
    query: Annotated[str | None, Query()] = None,
    page: Annotated[
        int,
        Query(ge=DEFAULT_PARENT_GUARDIAN_PAGE),
    ] = DEFAULT_PARENT_GUARDIAN_PAGE,
    page_size: Annotated[
        int,
        Query(
            ge=MIN_PARENT_GUARDIAN_PAGE_SIZE,
            le=MAX_PARENT_GUARDIAN_PAGE_SIZE,
        ),
    ] = DEFAULT_PARENT_GUARDIAN_PAGE_SIZE,
) -> ParentGuardianListResponse:
    """Return one filtered page of shared parent guardians."""
    result = await mediator.send(
        ListParentGuardiansQuery(
            query=query,
            page=page,
            page_size=page_size,
        )
    )
    return ParentGuardianListResponse.from_views(
        result.items,
        total=result.total,
        page=result.page,
        page_size=result.page_size,
    )


@router.get(
    "/master-data/parent-guardian-relations",
    response_model=ParentGuardianRelationListResponse,
    operation_id="list_parent_guardian_relations",
)
@inject
async def list_parent_guardian_relations(
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ParentGuardianRelationListResponse:
    """Return every active parent guardian relation."""
    result = await mediator.send(ListParentGuardianRelationsQuery())
    return ParentGuardianRelationListResponse.from_views(result.items)


@router.get(
    "/parent-guardians/{parent_guardian_id}/students",
    response_model=ParentGuardianStudentListResponse,
    operation_id="list_parent_guardian_students",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The parent guardian does not exist.",
        },
    },
)
@inject
async def list_parent_guardian_students(
    parent_guardian_id: uuid.UUID,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ParentGuardianStudentListResponse:
    """Return every student linked to a parent guardian."""
    try:
        result = await mediator.send(
            ListParentGuardianStudentsQuery(parent_guardian_id=parent_guardian_id)
        )
    except ParentGuardianNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=PARENT_GUARDIAN_NOT_FOUND_DETAIL,
        ) from error

    return ParentGuardianStudentListResponse.from_views(result.items)


@router.put(
    "/parent-guardians/{parent_guardian_id}",
    response_model=ParentGuardianResponse,
    operation_id="update_parent_guardian_profile",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The parent guardian does not exist.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": "Guardian contact values or references are invalid.",
        },
    },
)
@inject
async def update_parent_guardian_profile(
    parent_guardian_id: uuid.UUID,
    payload: UpdateParentGuardianProfileRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> ParentGuardianResponse:
    """Update a shared parent guardian profile and all its linked students see it."""
    try:
        result = await mediator.send(
            UpdateParentGuardianProfileCommand(
                parent_guardian_id=parent_guardian_id,
                profile=ParentGuardianProfileUpdate(
                    full_name=payload.full_name,
                    saint_name=payload.saint_name,
                    job=payload.job,
                    note=payload.note,
                    contacts=tuple(
                        ContactEntry(
                            id=contact.id,
                            contact_type_id=contact.contact_type_id,
                            value=contact.value,
                            is_primary=contact.is_primary,
                            note=contact.note,
                        )
                        for contact in payload.contacts
                    ),
                ),
            )
        )
    except ParentGuardianNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=PARENT_GUARDIAN_NOT_FOUND_DETAIL,
        ) from error
    except ParentGuardianContactNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=PARENT_GUARDIAN_CONTACT_NOT_FOUND_DETAIL,
        ) from error
    except InvalidContactPrimaryError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_CONTACT_PRIMARY_DETAIL,
        ) from error
    except DuplicateContactError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=DUPLICATE_CONTACT_DETAIL,
        ) from error
    except ContactTypeUnavailableError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=CONTACT_TYPE_UNAVAILABLE_DETAIL,
        ) from error

    return ParentGuardianResponse.from_view(result.item)
