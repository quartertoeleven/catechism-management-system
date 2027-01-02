"""Catechist controller."""

import uuid
from typing import Annotated, Final

from application.common.auth import Session
from application.directory.catechist_profile_fields import (
    UpdateCatechistProfileRequest,
)
from application.directory.catechist_responses import (
    CatechistProfileResponse,
)
from application.directory.commands.clear_catechist_avatar.clear_catechist_avatar_command import (
    ClearCatechistAvatarCommand,
)
from application.directory.commands.create_catechist.create_catechist_command import (
    CreateCatechistCommand,
)
from application.directory.commands.create_catechist.create_catechist_request import (
    CreateCatechistRequest,
)
from application.directory.commands.set_catechist_active.set_catechist_active_command import (
    SetCatechistActiveCommand,
)
from application.directory.commands.set_catechist_active.set_catechist_active_request import (
    SetCatechistActiveRequest,
)
from application.directory.commands.update_catechist_avatar.update_catechist_avatar_command import (
    UpdateCatechistAvatarCommand,
)
from application.directory.commands.update_catechist_profile.update_catechist_profile_command import (
    CatechistContactSectionUpdate,
    CatechistContactUpdate,
    CatechistPersonalUpdate,
    CatechistSacramentUpdate,
    UpdateCatechistProfileCommand,
)
from application.directory.queries.get_catechist_avatar.get_catechist_avatar_query import (
    GetCatechistAvatarQuery,
)
from application.directory.queries.get_catechist_profile.get_catechist_profile_query import (
    GetCatechistProfileQuery,
)
from application.directory.queries.list_catechists.list_catechists_query import (
    DEFAULT_CATECHIST_PAGE,
    DEFAULT_CATECHIST_PAGE_SIZE,
    MAX_CATECHIST_PAGE_SIZE,
    MIN_CATECHIST_PAGE_SIZE,
    ListCatechistsQuery,
)
from application.directory.queries.list_catechists.list_catechists_response import (
    CatechistListResponse,
)
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from domain.directory.constants import AVATAR_MAX_BYTES
from domain.directory.errors import (
    AvatarTooLargeError,
    CatechistAvatarNotFoundError,
    CatechistCodeAlreadyExistsError,
    CatechistContactNotFoundError,
    CatechistNotFoundError,
    ContactTypeUnavailableError,
    DuplicateCatechistContactError,
    InvalidAvatarImageError,
    InvalidCatechistCodeError,
    InvalidContactPrimaryError,
    InvalidPatronSaintDayError,
)
from domain.master_data.errors import CatechistTitleNotFoundError
from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    Response,
    UploadFile,
    status,
)
from pydantic import BaseModel

from admin_dashboard_api.dependencies import require_session

CATECHIST_NOT_FOUND_DETAIL: Final[str] = "catechist_not_found"
CATECHIST_CODE_ALREADY_EXISTS_DETAIL: Final[str] = "catechist_code_already_exists"
INVALID_CATECHIST_CODE_DETAIL: Final[str] = "invalid_catechist_code"
INVALID_PATRON_SAINT_DAY_DETAIL: Final[str] = "invalid_patron_saint_day"
INVALID_CONTACT_PRIMARY_DETAIL: Final[str] = "invalid_contact_primary"
DUPLICATE_CATECHIST_CONTACT_DETAIL: Final[str] = "duplicate_catechist_contact"
CATECHIST_CONTACT_NOT_FOUND_DETAIL: Final[str] = "catechist_contact_not_found"
CONTACT_TYPE_UNAVAILABLE_DETAIL: Final[str] = "contact_type_unavailable"
CATECHIST_TITLE_NOT_FOUND_DETAIL: Final[str] = "catechist_title_not_found"
CATECHIST_AVATAR_NOT_FOUND_DETAIL: Final[str] = "catechist_avatar_not_found"
INVALID_AVATAR_IMAGE_DETAIL: Final[str] = "invalid_avatar_image"
AVATAR_TOO_LARGE_DETAIL: Final[str] = "avatar_too_large"
AVATAR_CACHE_CONTROL: Final[str] = "private, no-store"
AVATAR_MEDIA_TYPE: Final[str] = "image/jpeg"

router = APIRouter(tags=["catechists"])


class ApiErrorResponse(BaseModel):
    """Error body returned by the API."""

    detail: str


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
    is_active: Annotated[bool | None, Query()] = None,
    assigned: Annotated[bool | None, Query()] = None,
    study_year_code: Annotated[str | None, Query()] = None,
    page: Annotated[int, Query(ge=DEFAULT_CATECHIST_PAGE)] = (DEFAULT_CATECHIST_PAGE),
    page_size: Annotated[
        int,
        Query(ge=MIN_CATECHIST_PAGE_SIZE, le=MAX_CATECHIST_PAGE_SIZE),
    ] = DEFAULT_CATECHIST_PAGE_SIZE,
) -> CatechistListResponse:
    """Return one filtered page of catechists."""
    result = await mediator.send(
        ListCatechistsQuery(
            include_inactive=include_inactive,
            is_active=is_active,
            assigned=assigned,
            query=query,
            ids=ids,
            study_year_code=study_year_code,
            page=page,
            page_size=page_size,
        )
    )
    return CatechistListResponse.from_views(
        result.items,
        total=result.total,
        page=result.page,
        page_size=result.page_size,
    )


@router.post(
    "/catechists",
    response_model=CatechistProfileResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_catechist",
    responses={
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The catechist code is already in use.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": "The code, title or profile values are invalid.",
        },
    },
)
@inject
async def create_catechist(
    payload: CreateCatechistRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> CatechistProfileResponse:
    """Create a new active catechist from personal information."""
    command = CreateCatechistCommand(
        code=payload.code,
        title_code=payload.title_code,
        saint_name=payload.saint_name,
        last_name=payload.last_name,
        middle_name=payload.middle_name,
        first_name=payload.first_name,
        gender=payload.gender,
        date_of_birth=payload.date_of_birth,
        patron_saint_day=payload.patron_saint_day,
        patron_saint_month=payload.patron_saint_month,
    )
    try:
        result = await mediator.send(command)
    except CatechistCodeAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=CATECHIST_CODE_ALREADY_EXISTS_DETAIL,
        ) from error
    except InvalidCatechistCodeError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_CATECHIST_CODE_DETAIL,
        ) from error
    except InvalidPatronSaintDayError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_PATRON_SAINT_DAY_DETAIL,
        ) from error
    except CatechistTitleNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=CATECHIST_TITLE_NOT_FOUND_DETAIL,
        ) from error

    return CatechistProfileResponse.from_view(result.item)


@router.get(
    "/catechists/{catechist_code}/profile",
    response_model=CatechistProfileResponse,
    operation_id="get_catechist_profile",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The catechist does not exist.",
        },
    },
)
@inject
async def get_catechist_profile(
    catechist_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> CatechistProfileResponse:
    """Return every editable profile section of a catechist."""
    try:
        result = await mediator.send(
            GetCatechistProfileQuery(catechist_code=catechist_code)
        )
    except CatechistNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CATECHIST_NOT_FOUND_DETAIL,
        ) from error

    return CatechistProfileResponse.from_view(result.item)


@router.put(
    "/catechists/{catechist_code}/profile",
    response_model=CatechistProfileResponse,
    operation_id="update_catechist_profile",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The catechist does not exist.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": "Profile references or values are invalid.",
        },
    },
)
@inject
async def update_catechist_profile(
    catechist_code: str,
    payload: UpdateCatechistProfileRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> CatechistProfileResponse:
    """Update every editable profile section of a catechist atomically."""
    command = UpdateCatechistProfileCommand(
        catechist_code=catechist_code,
        personal=CatechistPersonalUpdate(
            title_code=payload.personal.title_code,
            saint_name=payload.personal.saint_name,
            last_name=payload.personal.last_name,
            middle_name=payload.personal.middle_name,
            first_name=payload.personal.first_name,
            gender=payload.personal.gender,
            date_of_birth=payload.personal.date_of_birth,
            patron_saint_day=payload.personal.patron_saint_day,
            patron_saint_month=payload.personal.patron_saint_month,
        ),
        contact=CatechistContactSectionUpdate(
            address1=payload.contact.address1,
            address2=payload.contact.address2,
            contacts=tuple(
                CatechistContactUpdate(
                    id=contact.id,
                    contact_type_id=contact.contact_type_id,
                    value=contact.value,
                    is_primary=contact.is_primary,
                )
                for contact in payload.contact.contacts
            ),
        ),
        sacraments=CatechistSacramentUpdate(
            baptism_date=payload.sacraments.baptism_date,
            confirmation_date=payload.sacraments.confirmation_date,
            catechism_graduation_date=(payload.sacraments.catechism_graduation_date),
            catechist_promise_date=payload.sacraments.catechist_promise_date,
        ),
    )
    try:
        result = await mediator.send(command)
    except CatechistNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CATECHIST_NOT_FOUND_DETAIL,
        ) from error
    except InvalidPatronSaintDayError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_PATRON_SAINT_DAY_DETAIL,
        ) from error
    except InvalidContactPrimaryError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_CONTACT_PRIMARY_DETAIL,
        ) from error
    except DuplicateCatechistContactError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=DUPLICATE_CATECHIST_CONTACT_DETAIL,
        ) from error
    except CatechistContactNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=CATECHIST_CONTACT_NOT_FOUND_DETAIL,
        ) from error
    except ContactTypeUnavailableError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=CONTACT_TYPE_UNAVAILABLE_DETAIL,
        ) from error
    except CatechistTitleNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=CATECHIST_TITLE_NOT_FOUND_DETAIL,
        ) from error

    return CatechistProfileResponse.from_view(result.item)


@router.put(
    "/catechists/{catechist_id}/active",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="set_catechist_active",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The catechist does not exist.",
        },
    },
)
@inject
async def set_catechist_active(
    catechist_id: uuid.UUID,
    payload: SetCatechistActiveRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> None:
    """Activate or deactivate an existing catechist."""
    try:
        await mediator.send(
            SetCatechistActiveCommand(
                catechist_id=catechist_id,
                is_active=payload.is_active,
            )
        )
    except CatechistNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CATECHIST_NOT_FOUND_DETAIL,
        ) from error


@router.get(
    "/catechists/{catechist_code}/avatar",
    operation_id="get_catechist_avatar",
    response_class=Response,
    responses={
        status.HTTP_200_OK: {
            "description": "The catechist's stored JPEG avatar.",
            "content": {AVATAR_MEDIA_TYPE: {}},
        },
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The catechist or avatar does not exist.",
        },
    },
)
@inject
async def get_catechist_avatar(
    catechist_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> Response:
    """Return a catechist's stored avatar."""
    try:
        result = await mediator.send(
            GetCatechistAvatarQuery(catechist_code=catechist_code)
        )
    except CatechistNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CATECHIST_NOT_FOUND_DETAIL,
        ) from error
    except CatechistAvatarNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CATECHIST_AVATAR_NOT_FOUND_DETAIL,
        ) from error

    return Response(
        content=result.avatar_data,
        media_type=AVATAR_MEDIA_TYPE,
        headers={"Cache-Control": AVATAR_CACHE_CONTROL},
    )


@router.put(
    "/catechists/{catechist_code}/avatar",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="update_catechist_avatar",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The catechist does not exist.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": "The uploaded avatar is invalid or too large.",
        },
    },
)
@inject
async def update_catechist_avatar(
    catechist_code: str,
    file: Annotated[UploadFile, File(description="JPEG avatar image.")],
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> Response:
    """Store a JPEG avatar for a catechist."""
    if file.content_type != AVATAR_MEDIA_TYPE:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_AVATAR_IMAGE_DETAIL,
        )

    avatar_data = await file.read(AVATAR_MAX_BYTES + 1)

    try:
        await mediator.send(
            UpdateCatechistAvatarCommand(
                catechist_code=catechist_code,
                avatar_data=avatar_data,
            )
        )
    except CatechistNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CATECHIST_NOT_FOUND_DETAIL,
        ) from error
    except InvalidAvatarImageError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_AVATAR_IMAGE_DETAIL,
        ) from error
    except AvatarTooLargeError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=AVATAR_TOO_LARGE_DETAIL,
        ) from error

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete(
    "/catechists/{catechist_code}/avatar",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_catechist_avatar",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The catechist does not exist.",
        },
    },
)
@inject
async def delete_catechist_avatar(
    catechist_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> Response:
    """Remove a catechist's stored avatar."""
    try:
        await mediator.send(ClearCatechistAvatarCommand(catechist_code=catechist_code))
    except CatechistNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CATECHIST_NOT_FOUND_DETAIL,
        ) from error

    return Response(status_code=status.HTTP_204_NO_CONTENT)
