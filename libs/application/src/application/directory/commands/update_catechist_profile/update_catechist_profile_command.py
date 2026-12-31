"""Command updating every editable section of a catechist profile."""

import uuid
from dataclasses import dataclass
from datetime import date

from cqrs import Request, Response
from domain.directory.enums import Gender

from application.directory.catechist_views import CatechistProfileView


@dataclass(frozen=True, slots=True)
class CatechistPersonalUpdate:
    """Personal section values in a profile update."""

    title_code: str
    saint_name: str | None
    last_name: str
    middle_name: str | None
    first_name: str
    gender: Gender
    date_of_birth: date | None
    patron_saint_day: int | None
    patron_saint_month: int | None


@dataclass(frozen=True, slots=True)
class CatechistContactUpdate:
    """Contact entry values in a profile update."""

    id: uuid.UUID | None
    contact_type_id: uuid.UUID
    value: str
    is_primary: bool


@dataclass(frozen=True, slots=True)
class CatechistContactSectionUpdate:
    """Contact section values in a profile update."""

    address1: str | None
    address2: str | None
    contacts: tuple[CatechistContactUpdate, ...]


@dataclass(frozen=True, slots=True)
class CatechistSacramentUpdate:
    """Sacrament section values in a profile update."""

    baptism_date: date | None
    confirmation_date: date | None
    catechism_graduation_date: date | None
    catechist_promise_date: date | None


class UpdateCatechistProfileResult(Response):
    """Catechist profile updated by the command."""

    item: CatechistProfileView


class UpdateCatechistProfileCommand(Request[UpdateCatechistProfileResult]):
    """Ask to update all profile sections of a catechist."""

    catechist_code: str
    personal: CatechistPersonalUpdate
    contact: CatechistContactSectionUpdate
    sacraments: CatechistSacramentUpdate
