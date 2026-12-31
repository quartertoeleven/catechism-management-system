"""Response models for catechist use cases."""

import uuid
from datetime import date
from typing import Self

from domain.directory.enums import Gender
from pydantic import BaseModel

from application.directory.catechist_views import (
    CatechistContactTypeView,
    CatechistContactView,
    CatechistProfileContactView,
    CatechistProfilePersonalView,
    CatechistProfileSacramentView,
    CatechistProfileView,
    CatechistTitleView,
    CatechistUnitView,
    CatechistView,
)


class CatechistUnitResponse(BaseModel):
    """Unit assigned to a catechist in the selected study year."""

    id: uuid.UUID
    code: str
    name: str

    @classmethod
    def from_view(cls, view: CatechistUnitView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
        )


class CatechistResponse(BaseModel):
    """Catechist returned by the API."""

    id: uuid.UUID
    code: str
    full_name: str
    title_name: str | None
    saint_name: str | None
    is_active: bool
    current_units: list[CatechistUnitResponse]

    @classmethod
    def from_view(cls, view: CatechistView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            full_name=view.full_name,
            title_name=view.title_name,
            saint_name=view.saint_name,
            is_active=view.is_active,
            current_units=[
                CatechistUnitResponse.from_view(unit) for unit in view.current_units
            ],
        )


class CatechistTitleResponse(BaseModel):
    """Catechist title returned inside a profile."""

    id: uuid.UUID
    code: str
    name: str

    @classmethod
    def from_view(cls, view: CatechistTitleView) -> Self:
        """Build a response from a use-case view."""
        return cls(id=view.id, code=view.code, name=view.name)


class CatechistContactTypeResponse(BaseModel):
    """Contact type returned inside a profile."""

    id: uuid.UUID
    code: str
    name: str
    icon_name: str | None = None

    @classmethod
    def from_view(cls, view: CatechistContactTypeView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
            icon_name=view.icon_name,
        )


class CatechistContactResponse(BaseModel):
    """Contact entry returned inside a profile."""

    id: uuid.UUID
    contact_type: CatechistContactTypeResponse
    value: str
    is_primary: bool

    @classmethod
    def from_view(cls, view: CatechistContactView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            contact_type=CatechistContactTypeResponse.from_view(view.contact_type),
            value=view.value,
            is_primary=view.is_primary,
        )


class CatechistProfilePersonalResponse(BaseModel):
    """Personal section of a catechist profile."""

    title: CatechistTitleResponse
    saint_name: str | None = None
    last_name: str
    middle_name: str | None = None
    first_name: str
    gender: Gender
    date_of_birth: date | None = None
    patron_saint_day: int | None = None
    patron_saint_month: int | None = None

    @classmethod
    def from_view(cls, view: CatechistProfilePersonalView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            title=CatechistTitleResponse.from_view(view.title),
            saint_name=view.saint_name,
            last_name=view.last_name,
            middle_name=view.middle_name,
            first_name=view.first_name,
            gender=view.gender,
            date_of_birth=view.date_of_birth,
            patron_saint_day=view.patron_saint_day,
            patron_saint_month=view.patron_saint_month,
        )


class CatechistProfileContactResponse(BaseModel):
    """Contact section of a catechist profile."""

    address1: str | None = None
    address2: str | None = None
    contacts: list[CatechistContactResponse]

    @classmethod
    def from_view(cls, view: CatechistProfileContactView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            address1=view.address1,
            address2=view.address2,
            contacts=[
                CatechistContactResponse.from_view(contact) for contact in view.contacts
            ],
        )


class CatechistProfileSacramentResponse(BaseModel):
    """Sacrament section of a catechist profile."""

    baptism_date: date | None = None
    confirmation_date: date | None = None
    catechism_graduation_date: date | None = None
    catechist_promise_date: date | None = None

    @classmethod
    def from_view(cls, view: CatechistProfileSacramentView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            baptism_date=view.baptism_date,
            confirmation_date=view.confirmation_date,
            catechism_graduation_date=view.catechism_graduation_date,
            catechist_promise_date=view.catechist_promise_date,
        )


class CatechistProfileResponse(BaseModel):
    """Full catechist profile returned by the API."""

    id: uuid.UUID
    code: str
    is_active: bool
    has_avatar: bool
    personal: CatechistProfilePersonalResponse
    contact: CatechistProfileContactResponse
    sacraments: CatechistProfileSacramentResponse

    @classmethod
    def from_view(cls, view: CatechistProfileView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            is_active=view.is_active,
            has_avatar=view.has_avatar,
            personal=CatechistProfilePersonalResponse.from_view(view.personal),
            contact=CatechistProfileContactResponse.from_view(view.contact),
            sacraments=CatechistProfileSacramentResponse.from_view(view.sacraments),
        )
