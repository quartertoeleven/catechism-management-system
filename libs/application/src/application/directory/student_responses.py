"""Response models for student and parent guardian use cases."""

from __future__ import annotations

import uuid
from datetime import date
from typing import Self

from domain.directory.enums import Gender
from pydantic import BaseModel

from application.directory.student_views import (
    ContactTypeView,
    ContactView,
    ParentGuardianRelationView,
    ParentGuardianView,
    StudentParentGuardianView,
    StudentProfileContactView,
    StudentProfileParishView,
    StudentProfilePersonalView,
    StudentProfileView,
    StudentView,
)


class StudentContactTypeResponse(BaseModel):
    """Contact type returned inside a student profile."""

    id: uuid.UUID
    code: str
    name: str
    icon_name: str | None = None

    @classmethod
    def from_view(cls, view: ContactTypeView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
            icon_name=view.icon_name,
        )


class StudentContactResponse(BaseModel):
    """Contact entry returned inside a student profile."""

    id: uuid.UUID
    contact_type: StudentContactTypeResponse
    value: str
    is_primary: bool
    note: str | None = None

    @classmethod
    def from_view(cls, view: ContactView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            contact_type=StudentContactTypeResponse.from_view(view.contact_type),
            value=view.value,
            is_primary=view.is_primary,
            note=view.note,
        )


class ParentGuardianContactTypeResponse(BaseModel):
    """Contact type returned inside a parent guardian response."""

    id: uuid.UUID
    code: str
    name: str
    icon_name: str | None = None

    @classmethod
    def from_view(cls, view: ContactTypeView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
            icon_name=view.icon_name,
        )


class ParentGuardianContactResponse(BaseModel):
    """Contact entry returned inside a parent guardian response."""

    id: uuid.UUID
    contact_type: ParentGuardianContactTypeResponse
    value: str
    is_primary: bool
    note: str | None = None

    @classmethod
    def from_view(cls, view: ContactView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            contact_type=ParentGuardianContactTypeResponse.from_view(view.contact_type),
            value=view.value,
            is_primary=view.is_primary,
            note=view.note,
        )


class ParentGuardianResponse(BaseModel):
    """Shared parent or guardian returned by the API."""

    id: uuid.UUID
    full_name: str
    saint_name: str | None = None
    job: str | None = None
    note: str | None = None
    contacts: list[ParentGuardianContactResponse]

    @classmethod
    def from_view(cls, view: ParentGuardianView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            full_name=view.full_name,
            saint_name=view.saint_name,
            job=view.job,
            note=view.note,
            contacts=[
                ParentGuardianContactResponse.from_view(contact)
                for contact in view.contacts
            ],
        )


class ParentGuardianListResponse(BaseModel):
    """One page of parent guardians."""

    items: list[ParentGuardianResponse]
    total: int
    page: int
    page_size: int

    @classmethod
    def from_views(
        cls,
        views: list[ParentGuardianView],
        *,
        total: int,
        page: int,
        page_size: int,
    ) -> Self:
        """Build a paged list response from use-case views."""
        return cls(
            items=[ParentGuardianResponse.from_view(view) for view in views],
            total=total,
            page=page,
            page_size=page_size,
        )


class StudentParentGuardianRelationResponse(BaseModel):
    """Relation of a parent guardian to a student."""

    id: uuid.UUID
    code: str
    name: str

    @classmethod
    def from_view(cls, view: ParentGuardianRelationView) -> Self:
        """Build a response from a use-case view."""
        return cls(id=view.id, code=view.code, name=view.name)


class StudentParentGuardianResponse(BaseModel):
    """Linked parent guardian returned inside a student profile."""

    id: uuid.UUID
    relation: StudentParentGuardianRelationResponse
    parent_guardian: ParentGuardianResponse

    @classmethod
    def from_view(cls, view: StudentParentGuardianView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            relation=StudentParentGuardianRelationResponse.from_view(view.relation),
            parent_guardian=ParentGuardianResponse.from_view(view.parent_guardian),
        )


class StudentResponse(BaseModel):
    """Student returned by the list endpoint."""

    id: uuid.UUID
    code: str
    full_name: str
    saint_name: str | None = None
    gender: Gender
    date_of_birth: date | None = None
    is_active: bool

    @classmethod
    def from_view(cls, view: StudentView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            full_name=view.full_name,
            saint_name=view.saint_name,
            gender=view.gender,
            date_of_birth=view.date_of_birth,
            is_active=view.is_active,
        )


class StudentProfilePersonalResponse(BaseModel):
    """Personal section of a student profile."""

    saint_name: str | None = None
    last_name: str
    middle_name: str | None = None
    first_name: str
    gender: Gender
    date_of_birth: date | None = None
    patron_saint_day: int | None = None
    patron_saint_month: int | None = None

    @classmethod
    def from_view(cls, view: StudentProfilePersonalView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            saint_name=view.saint_name,
            last_name=view.last_name,
            middle_name=view.middle_name,
            first_name=view.first_name,
            gender=view.gender,
            date_of_birth=view.date_of_birth,
            patron_saint_day=view.patron_saint_day,
            patron_saint_month=view.patron_saint_month,
        )


class StudentProfileParishResponse(BaseModel):
    """Parish section of a student profile."""

    parish: str | None = None
    parish_zone: str | None = None
    parish_sub_zone: str | None = None

    @classmethod
    def from_view(cls, view: StudentProfileParishView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            parish=view.parish,
            parish_zone=view.parish_zone,
            parish_sub_zone=view.parish_sub_zone,
        )


class StudentProfileContactResponse(BaseModel):
    """Contact section of a student profile."""

    address1: str | None = None
    address2: str | None = None
    contacts: list[StudentContactResponse]

    @classmethod
    def from_view(cls, view: StudentProfileContactView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            address1=view.address1,
            address2=view.address2,
            contacts=[
                StudentContactResponse.from_view(contact) for contact in view.contacts
            ],
        )


class StudentProfileResponse(BaseModel):
    """Full student profile returned by the API."""

    id: uuid.UUID
    code: str
    is_active: bool
    personal: StudentProfilePersonalResponse
    parish: StudentProfileParishResponse
    contact: StudentProfileContactResponse
    parent_guardians: list[StudentParentGuardianResponse]

    @classmethod
    def from_view(cls, view: StudentProfileView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            is_active=view.is_active,
            personal=StudentProfilePersonalResponse.from_view(view.personal),
            parish=StudentProfileParishResponse.from_view(view.parish),
            contact=StudentProfileContactResponse.from_view(view.contact),
            parent_guardians=[
                StudentParentGuardianResponse.from_view(link)
                for link in view.parent_guardians
            ],
        )


class StudentListResponse(BaseModel):
    """One page of students."""

    items: list[StudentResponse]
    total: int
    page: int
    page_size: int

    @classmethod
    def from_views(
        cls,
        views: list[StudentView],
        *,
        total: int,
        page: int,
        page_size: int,
    ) -> Self:
        """Build a paged list response from use-case views."""
        return cls(
            items=[StudentResponse.from_view(view) for view in views],
            total=total,
            page=page,
            page_size=page_size,
        )


class ParentGuardianRelationListResponse(BaseModel):
    """Collection of parent guardian relations."""

    items: list[StudentParentGuardianRelationResponse]

    @classmethod
    def from_views(
        cls,
        views: list[ParentGuardianRelationView],
    ) -> Self:
        """Build a list response from use-case views."""
        return cls(
            items=[
                StudentParentGuardianRelationResponse.from_view(view) for view in views
            ]
        )


class ParentGuardianStudentListResponse(BaseModel):
    """Students linked to a parent guardian."""

    items: list[StudentResponse]

    @classmethod
    def from_views(
        cls,
        views: list[StudentView],
    ) -> Self:
        """Build a list response from use-case views."""
        return cls(items=[StudentResponse.from_view(view) for view in views])
