"""Student controller."""

import uuid
from typing import Annotated, Final

from application.common.auth import Session
from application.directory.commands.add_student_parent_guardian.add_student_parent_guardian_command import (
    AddStudentParentGuardianCommand,
    NewParentGuardianInput,
)
from application.directory.commands.change_student_parent_guardian_relation.change_student_parent_guardian_relation_command import (
    ChangeStudentParentGuardianRelationCommand,
)
from application.directory.commands.create_student.create_student_command import (
    CreateStudentCommand,
)
from application.directory.commands.remove_student_parent_guardian.remove_student_parent_guardian_command import (
    RemoveStudentParentGuardianCommand,
)
from application.directory.commands.update_student_profile.update_student_profile_command import (
    StudentContactSectionUpdate,
    StudentContactUpdate,
    StudentParishUpdate,
    StudentPersonalUpdate,
    UpdateStudentProfileCommand,
)
from application.directory.contact_entries import ContactEntry
from application.directory.queries.get_student_profile.get_student_profile_query import (
    GetStudentProfileQuery,
)
from application.directory.queries.list_students.list_students_query import (
    DEFAULT_STUDENT_PAGE,
    DEFAULT_STUDENT_PAGE_SIZE,
    MAX_STUDENT_PAGE_SIZE,
    MIN_STUDENT_PAGE_SIZE,
    ListStudentsQuery,
)
from application.directory.student_profile_fields import (
    AddStudentParentGuardianRequest,
    CreateStudentRequest,
    UpdateStudentParentGuardianRequest,
    UpdateStudentProfileRequest,
    split_student_full_name,
)
from application.directory.student_responses import (
    StudentListResponse,
    StudentProfileResponse,
)
from cqrs import RequestMediator
from dishka.integrations.fastapi import FromDishka, inject
from domain.directory.errors import (
    ContactTypeUnavailableError,
    DuplicateContactError,
    DuplicateParentGuardianLinkError,
    InvalidContactPrimaryError,
    InvalidPatronSaintDayError,
    InvalidStudentCodeError,
    ParentGuardianNotFoundError,
    StudentContactNotFoundError,
    StudentNotFoundError,
    StudentParentGuardianLinkNotFoundError,
)
from domain.master_data.errors import (
    ParentGuardianRelationNotFoundError,
    StudyYearNotFoundError,
    StudyYearReadonlyError,
)
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel

from admin_dashboard_api.dependencies import require_session

STUDENT_NOT_FOUND_DETAIL: Final[str] = "student_not_found"
STUDENT_CONTACT_NOT_FOUND_DETAIL: Final[str] = "student_contact_not_found"
STUDENT_PARENT_GUARDIAN_LINK_NOT_FOUND_DETAIL: Final[str] = (
    "student_parent_guardian_link_not_found"
)
INVALID_PATRON_SAINT_DAY_DETAIL: Final[str] = "invalid_patron_saint_day"
INVALID_CONTACT_PRIMARY_DETAIL: Final[str] = "invalid_contact_primary"
DUPLICATE_CONTACT_DETAIL: Final[str] = "duplicate_contact"
CONTACT_TYPE_UNAVAILABLE_DETAIL: Final[str] = "contact_type_unavailable"
PARENT_GUARDIAN_NOT_FOUND_DETAIL: Final[str] = "parent_guardian_not_found"
PARENT_GUARDIAN_RELATION_NOT_FOUND_DETAIL: Final[str] = (
    "parent_guardian_relation_not_found"
)
DUPLICATE_PARENT_GUARDIAN_LINK_DETAIL: Final[str] = "duplicate_parent_guardian_link"
STUDY_YEAR_NOT_FOUND_DETAIL: Final[str] = "study_year_not_found"
STUDY_YEAR_READONLY_DETAIL: Final[str] = "study_year_readonly"
INVALID_STUDENT_CODE_DETAIL: Final[str] = "invalid_student_code"

router = APIRouter(tags=["students"])


class ApiErrorResponse(BaseModel):
    """Error body returned by the API."""

    detail: str


@router.get(
    "/students",
    response_model=StudentListResponse,
    operation_id="list_students",
)
@inject
async def list_students(
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
    query: Annotated[str | None, Query()] = None,
    ids: Annotated[list[uuid.UUID] | None, Query()] = None,
    is_active: Annotated[bool | None, Query()] = None,
    page: Annotated[int, Query(ge=DEFAULT_STUDENT_PAGE)] = DEFAULT_STUDENT_PAGE,
    page_size: Annotated[
        int,
        Query(ge=MIN_STUDENT_PAGE_SIZE, le=MAX_STUDENT_PAGE_SIZE),
    ] = DEFAULT_STUDENT_PAGE_SIZE,
) -> StudentListResponse:
    """Return one filtered page of students."""
    result = await mediator.send(
        ListStudentsQuery(
            query=query,
            is_active=is_active,
            ids=ids,
            page=page,
            page_size=page_size,
        )
    )
    return StudentListResponse.from_views(
        result.items,
        total=result.total,
        page=result.page,
        page_size=result.page_size,
    )


@router.post(
    "/students",
    response_model=StudentProfileResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_student",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The selected or current study year does not exist.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The selected study year is read-only.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": "The profile values or generated code are invalid.",
        },
    },
)
@inject
async def create_student(
    payload: CreateStudentRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudentProfileResponse:
    """Create a new active student with a backend-generated code."""
    last_name, middle_name, first_name = split_student_full_name(payload.full_name)
    try:
        result = await mediator.send(
            CreateStudentCommand(
                study_year_code=payload.study_year_code,
                saint_name=payload.saint_name,
                last_name=last_name,
                middle_name=middle_name,
                first_name=first_name,
                gender=payload.gender,
                date_of_birth=payload.date_of_birth,
                patron_saint_day=payload.patron_saint_day,
                patron_saint_month=payload.patron_saint_month,
            )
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
    except InvalidPatronSaintDayError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_PATRON_SAINT_DAY_DETAIL,
        ) from error
    except InvalidStudentCodeError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_STUDENT_CODE_DETAIL,
        ) from error

    return StudentProfileResponse.from_view(result.item)


@router.get(
    "/students/{student_code}/profile",
    response_model=StudentProfileResponse,
    operation_id="get_student_profile",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The student does not exist.",
        },
    },
)
@inject
async def get_student_profile(
    student_code: str,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudentProfileResponse:
    """Return every editable profile section of a student."""
    try:
        result = await mediator.send(GetStudentProfileQuery(student_code=student_code))
    except StudentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDENT_NOT_FOUND_DETAIL,
        ) from error

    return StudentProfileResponse.from_view(result.item)


@router.put(
    "/students/{student_code}/profile",
    response_model=StudentProfileResponse,
    operation_id="update_student_profile",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The student does not exist.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": "Profile references or values are invalid.",
        },
    },
)
@inject
async def update_student_profile(
    student_code: str,
    payload: UpdateStudentProfileRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudentProfileResponse:
    """Update every editable profile section of a student atomically."""
    command = UpdateStudentProfileCommand(
        student_code=student_code,
        personal=StudentPersonalUpdate(
            saint_name=payload.personal.saint_name,
            last_name=payload.personal.last_name,
            middle_name=payload.personal.middle_name,
            first_name=payload.personal.first_name,
            gender=payload.personal.gender,
            date_of_birth=payload.personal.date_of_birth,
            patron_saint_day=payload.personal.patron_saint_day,
            patron_saint_month=payload.personal.patron_saint_month,
        ),
        parish=StudentParishUpdate(
            parish=payload.parish.parish,
            parish_zone=payload.parish.parish_zone,
            parish_sub_zone=payload.parish.parish_sub_zone,
        ),
        contact=StudentContactSectionUpdate(
            address1=payload.contact.address1,
            address2=payload.contact.address2,
            contacts=tuple(
                StudentContactUpdate(
                    id=contact.id,
                    contact_type_id=contact.contact_type_id,
                    value=contact.value,
                    is_primary=contact.is_primary,
                    note=contact.note,
                )
                for contact in payload.contact.contacts
            ),
        ),
    )
    try:
        result = await mediator.send(command)
    except StudentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDENT_NOT_FOUND_DETAIL,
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
    except DuplicateContactError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=DUPLICATE_CONTACT_DETAIL,
        ) from error
    except StudentContactNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=STUDENT_CONTACT_NOT_FOUND_DETAIL,
        ) from error
    except ContactTypeUnavailableError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=CONTACT_TYPE_UNAVAILABLE_DETAIL,
        ) from error

    return StudentProfileResponse.from_view(result.item)


@router.post(
    "/students/{student_code}/parent-guardians",
    response_model=StudentProfileResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="add_student_parent_guardian",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": ("The student, parent guardian or relation does not exist."),
        },
        status.HTTP_409_CONFLICT: {
            "model": ApiErrorResponse,
            "description": "The parent guardian is already linked to the student.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ApiErrorResponse,
            "description": "Guardian contact values or references are invalid.",
        },
    },
)
@inject
async def add_student_parent_guardian(
    student_code: str,
    payload: AddStudentParentGuardianRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudentProfileResponse:
    """Link an existing or newly created shared parent guardian to a student."""
    new_guardian = payload.new_parent_guardian
    command = AddStudentParentGuardianCommand(
        student_code=student_code,
        relation_id=payload.relation_id,
        parent_guardian_id=payload.parent_guardian_id,
        new_parent_guardian=(
            NewParentGuardianInput(
                full_name=new_guardian.full_name,
                saint_name=new_guardian.saint_name,
                job=new_guardian.job,
                note=new_guardian.note,
                contacts=tuple(
                    ContactEntry(
                        id=contact.id,
                        contact_type_id=contact.contact_type_id,
                        value=contact.value,
                        is_primary=contact.is_primary,
                        note=contact.note,
                    )
                    for contact in new_guardian.contacts
                ),
            )
            if new_guardian is not None
            else None
        ),
    )
    try:
        result = await mediator.send(command)
    except StudentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDENT_NOT_FOUND_DETAIL,
        ) from error
    except ParentGuardianNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=PARENT_GUARDIAN_NOT_FOUND_DETAIL,
        ) from error
    except ParentGuardianRelationNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=PARENT_GUARDIAN_RELATION_NOT_FOUND_DETAIL,
        ) from error
    except DuplicateParentGuardianLinkError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=DUPLICATE_PARENT_GUARDIAN_LINK_DETAIL,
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

    return StudentProfileResponse.from_view(result.item)


@router.put(
    "/students/{student_code}/parent-guardians/{link_id}",
    response_model=StudentProfileResponse,
    operation_id="change_student_parent_guardian_relation",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The student, link or relation does not exist.",
        },
    },
)
@inject
async def change_student_parent_guardian_relation(
    student_code: str,
    link_id: uuid.UUID,
    payload: UpdateStudentParentGuardianRequest,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudentProfileResponse:
    """Change the relation of an existing guardian link."""
    try:
        result = await mediator.send(
            ChangeStudentParentGuardianRelationCommand(
                student_code=student_code,
                link_id=link_id,
                relation_id=payload.relation_id,
            )
        )
    except StudentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDENT_NOT_FOUND_DETAIL,
        ) from error
    except StudentParentGuardianLinkNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDENT_PARENT_GUARDIAN_LINK_NOT_FOUND_DETAIL,
        ) from error
    except ParentGuardianRelationNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=PARENT_GUARDIAN_RELATION_NOT_FOUND_DETAIL,
        ) from error

    return StudentProfileResponse.from_view(result.item)


@router.delete(
    "/students/{student_code}/parent-guardians/{link_id}",
    response_model=StudentProfileResponse,
    operation_id="remove_student_parent_guardian",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ApiErrorResponse,
            "description": "The student or guardian link does not exist.",
        },
    },
)
@inject
async def remove_student_parent_guardian(
    student_code: str,
    link_id: uuid.UUID,
    _session: Annotated[Session, Depends(require_session)],
    mediator: FromDishka[RequestMediator],
) -> StudentProfileResponse:
    """Remove a guardian link from a student without deleting the guardian."""
    try:
        result = await mediator.send(
            RemoveStudentParentGuardianCommand(
                student_code=student_code,
                link_id=link_id,
            )
        )
    except StudentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDENT_NOT_FOUND_DETAIL,
        ) from error
    except StudentParentGuardianLinkNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=STUDENT_PARENT_GUARDIAN_LINK_NOT_FOUND_DETAIL,
        ) from error

    return StudentProfileResponse.from_view(result.item)
