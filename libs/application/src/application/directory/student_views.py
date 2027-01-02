"""Transport-neutral views for student use cases."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import date

from domain.directory.contact import Contact
from domain.directory.enums import Gender
from domain.directory.parent_guardian import ParentGuardian
from domain.directory.student import Student
from domain.directory.student_parent_guardian import StudentParentGuardian
from domain.master_data.contact_type import ContactType
from domain.master_data.parent_guardian_relation import ParentGuardianRelation


@dataclass(frozen=True, slots=True)
class ContactTypeView:
    """Contact type exposed in a profile or guardian entry."""

    id: uuid.UUID
    code: str
    name: str
    icon_name: str | None

    @classmethod
    def from_entity(cls, entity: ContactType) -> ContactTypeView:
        """Build a view from a contact type entity."""
        return cls(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            icon_name=entity.icon_name,
        )


@dataclass(frozen=True, slots=True)
class ContactView:
    """Contact entry exposed in a profile or guardian entry."""

    id: uuid.UUID
    contact_type: ContactTypeView
    value: str
    is_primary: bool
    note: str | None

    @classmethod
    def from_entity(cls, entity: Contact) -> ContactView:
        """Build a view from a contact entity."""
        if entity.contact_type is None:
            raise ValueError("Contact type must be loaded to build a contact view.")
        return cls(
            id=entity.id,
            contact_type=ContactTypeView.from_entity(entity.contact_type),
            value=entity.value,
            is_primary=entity.is_primary,
            note=entity.note,
        )


@dataclass(frozen=True, slots=True)
class ParentGuardianView:
    """Shared parent or guardian exposed in student profiles and pickers."""

    id: uuid.UUID
    full_name: str
    saint_name: str | None
    job: str | None
    note: str | None
    contacts: tuple[ContactView, ...]

    @classmethod
    def from_entity(cls, entity: ParentGuardian) -> ParentGuardianView:
        """Build a view from a parent guardian entity."""
        return cls(
            id=entity.id,
            full_name=entity.full_name,
            saint_name=entity.saint_name,
            job=entity.job,
            note=entity.note,
            contacts=tuple(
                ContactView.from_entity(contact) for contact in entity.contacts
            ),
        )


@dataclass(frozen=True, slots=True)
class ParentGuardianRelationView:
    """Relation between a student and a parent guardian."""

    id: uuid.UUID
    code: str
    name: str

    @classmethod
    def from_entity(
        cls,
        entity: ParentGuardianRelation,
    ) -> ParentGuardianRelationView:
        """Build a view from a relation entity."""
        return cls(id=entity.id, code=entity.code, name=entity.name)


@dataclass(frozen=True, slots=True)
class StudentParentGuardianView:
    """Parent guardian link exposed inside a student profile."""

    id: uuid.UUID
    relation: ParentGuardianRelationView
    parent_guardian: ParentGuardianView

    @classmethod
    def from_entity(
        cls,
        entity: StudentParentGuardian,
    ) -> StudentParentGuardianView:
        """Build a view from a student parent guardian link."""
        if entity.relation is None:
            raise ValueError("Relation must be loaded to build a link view.")
        if entity.parent_guardian is None:
            raise ValueError("Parent guardian must be loaded to build a link view.")
        return cls(
            id=entity.id,
            relation=ParentGuardianRelationView.from_entity(entity.relation),
            parent_guardian=ParentGuardianView.from_entity(entity.parent_guardian),
        )


@dataclass(frozen=True, slots=True)
class StudentView:
    """Student exposed in list responses."""

    id: uuid.UUID
    code: str
    full_name: str
    saint_name: str | None
    gender: Gender
    date_of_birth: date | None
    is_active: bool

    @classmethod
    def from_entity(cls, entity: Student) -> StudentView:
        """Build a list view from a student entity."""
        return cls(
            id=entity.id,
            code=entity.code,
            full_name=entity.full_name,
            saint_name=entity.saint_name,
            gender=entity.gender,
            date_of_birth=entity.date_of_birth,
            is_active=entity.is_active,
        )


@dataclass(frozen=True, slots=True)
class StudentProfilePersonalView:
    """Personal section of a student profile."""

    saint_name: str | None
    last_name: str
    middle_name: str | None
    first_name: str
    gender: Gender
    date_of_birth: date | None
    patron_saint_day: int | None
    patron_saint_month: int | None


@dataclass(frozen=True, slots=True)
class StudentProfileParishView:
    """Parish section of a student profile."""

    parish: str | None
    parish_zone: str | None
    parish_sub_zone: str | None


@dataclass(frozen=True, slots=True)
class StudentProfileContactView:
    """Contact section of a student profile."""

    address1: str | None
    address2: str | None
    contacts: tuple[ContactView, ...]


@dataclass(frozen=True, slots=True)
class StudentProfileView:
    """Full student profile exposed to the API layer."""

    id: uuid.UUID
    code: str
    is_active: bool
    personal: StudentProfilePersonalView
    parish: StudentProfileParishView
    contact: StudentProfileContactView
    parent_guardians: tuple[StudentParentGuardianView, ...]

    @classmethod
    def from_entity(cls, entity: Student) -> StudentProfileView:
        """Build a profile view from a student entity."""
        return cls(
            id=entity.id,
            code=entity.code,
            is_active=entity.is_active,
            personal=StudentProfilePersonalView(
                saint_name=entity.saint_name,
                last_name=entity.last_name,
                middle_name=entity.middle_name,
                first_name=entity.first_name,
                gender=entity.gender,
                date_of_birth=entity.date_of_birth,
                patron_saint_day=entity.patron_saint_day,
                patron_saint_month=entity.patron_saint_month,
            ),
            parish=StudentProfileParishView(
                parish=entity.parish,
                parish_zone=entity.parish_zone,
                parish_sub_zone=entity.parish_sub_zone,
            ),
            contact=StudentProfileContactView(
                address1=entity.address1,
                address2=entity.address2,
                contacts=tuple(
                    ContactView.from_entity(contact) for contact in entity.contacts
                ),
            ),
            parent_guardians=tuple(
                StudentParentGuardianView.from_entity(link)
                for link in entity.parent_guardians
            ),
        )
