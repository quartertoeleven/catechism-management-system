"""Transport-neutral views for directory use cases."""

import uuid
from dataclasses import dataclass
from datetime import date

from domain.directory.catechist import Catechist
from domain.directory.contact import Contact
from domain.directory.enums import Gender
from domain.master_data.contact_type import ContactType
from domain.study_year.unit import Unit


@dataclass(frozen=True, slots=True)
class CatechistUnitView:
    """Unit assigned to a catechist in the selected study year."""

    id: uuid.UUID
    code: str
    name: str

    @classmethod
    def from_entity(cls, entity: Unit) -> CatechistUnitView:
        """Build a view from a unit entity."""
        return cls(
            id=entity.id,
            code=entity.code,
            name=entity.name,
        )


@dataclass(frozen=True, slots=True)
class CatechistView:
    """Catechist exposed to the API layer."""

    id: uuid.UUID
    code: str
    full_name: str
    title_name: str | None
    saint_name: str | None
    is_active: bool
    current_units: tuple[CatechistUnitView, ...] = ()

    @classmethod
    def from_entity(
        cls,
        entity: Catechist,
        *,
        current_units: tuple[CatechistUnitView, ...] = (),
    ) -> CatechistView:
        """Build a view from a domain entity."""
        return cls(
            id=entity.id,
            code=entity.code,
            full_name=entity.full_name,
            title_name=entity.title_name,
            saint_name=entity.saint_name,
            is_active=entity.is_active,
            current_units=current_units,
        )


@dataclass(frozen=True, slots=True)
class CatechistTitleView:
    """Catechist title exposed in a profile."""

    id: uuid.UUID
    code: str
    name: str


@dataclass(frozen=True, slots=True)
class CatechistContactTypeView:
    """Contact type exposed in a profile."""

    id: uuid.UUID
    code: str
    name: str
    icon_name: str | None

    @classmethod
    def from_entity(cls, entity: ContactType) -> CatechistContactTypeView:
        """Build a view from a contact type entity."""
        return cls(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            icon_name=entity.icon_name,
        )


@dataclass(frozen=True, slots=True)
class CatechistContactView:
    """Contact entry exposed in a profile."""

    id: uuid.UUID
    contact_type: CatechistContactTypeView
    value: str
    is_primary: bool

    @classmethod
    def from_entity(cls, entity: Contact) -> CatechistContactView:
        """Build a view from a contact entity."""
        if entity.contact_type is None:
            raise ValueError("Contact type must be loaded to build a profile view.")
        return cls(
            id=entity.id,
            contact_type=CatechistContactTypeView.from_entity(entity.contact_type),
            value=entity.value,
            is_primary=entity.is_primary,
        )


@dataclass(frozen=True, slots=True)
class CatechistProfilePersonalView:
    """Personal section of a catechist profile."""

    title: CatechistTitleView
    saint_name: str | None
    last_name: str
    middle_name: str | None
    first_name: str
    gender: Gender
    date_of_birth: date | None
    patron_saint_day: int | None
    patron_saint_month: int | None


@dataclass(frozen=True, slots=True)
class CatechistProfileContactView:
    """Contact section of a catechist profile."""

    address1: str | None
    address2: str | None
    contacts: tuple[CatechistContactView, ...]


@dataclass(frozen=True, slots=True)
class CatechistProfileSacramentView:
    """Sacrament section of a catechist profile."""

    baptism_date: date | None
    confirmation_date: date | None
    catechism_graduation_date: date | None
    catechist_promise_date: date | None


@dataclass(frozen=True, slots=True)
class CatechistProfileView:
    """Full catechist profile exposed to the API layer."""

    id: uuid.UUID
    code: str
    is_active: bool
    has_avatar: bool
    personal: CatechistProfilePersonalView
    contact: CatechistProfileContactView
    sacraments: CatechistProfileSacramentView

    @classmethod
    def from_entity(cls, entity: Catechist) -> CatechistProfileView:
        """Build a profile view from a catechist entity."""
        return cls(
            id=entity.id,
            code=entity.code,
            is_active=entity.is_active,
            has_avatar=entity.has_avatar,
            personal=CatechistProfilePersonalView(
                title=CatechistTitleView(
                    id=entity.title_id,
                    code=entity.title_code or "",
                    name=entity.title_name or "",
                ),
                saint_name=entity.saint_name,
                last_name=entity.last_name,
                middle_name=entity.middle_name,
                first_name=entity.first_name,
                gender=entity.gender,
                date_of_birth=entity.date_of_birth,
                patron_saint_day=entity.patron_saint_day,
                patron_saint_month=entity.patron_saint_month,
            ),
            contact=CatechistProfileContactView(
                address1=entity.address1,
                address2=entity.address2,
                contacts=tuple(
                    CatechistContactView.from_entity(contact)
                    for contact in entity.contacts
                ),
            ),
            sacraments=CatechistProfileSacramentView(
                baptism_date=entity.baptism_date,
                confirmation_date=entity.confirmation_date,
                catechism_graduation_date=entity.catechism_graduation_date,
                catechist_promise_date=entity.catechist_promise_date,
            ),
        )
