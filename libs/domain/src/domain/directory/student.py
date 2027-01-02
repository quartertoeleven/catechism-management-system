"""Student domain entity."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, replace
from datetime import date, datetime
from typing import Self

from domain.base_entity import BaseEntity, resolve_actor_code, resolve_timestamp
from domain.directory.constants import (
    STUDENT_CODE_MARKER,
    STUDENT_CODE_MAX_LENGTH,
    STUDENT_CODE_SEPARATOR,
    STUDENT_CODE_SEQUENCE_MIN,
    STUDENT_CODE_SEQUENCE_WIDTH,
)
from domain.directory.contact import Contact
from domain.directory.enums import Gender
from domain.directory.errors import (
    DuplicateParentGuardianLinkError,
    InvalidStudentCodeError,
    StudentParentGuardianLinkNotFoundError,
)
from domain.directory.student_parent_guardian import StudentParentGuardian
from domain.directory.validation import (
    validate_contacts,
    validate_patron_saint_day,
)


def format_student_code(*, study_year_code: str, sequence: int) -> str:
    """Return a student code from a study year code and positive sequence."""
    if not study_year_code.strip() or sequence < STUDENT_CODE_SEQUENCE_MIN:
        raise InvalidStudentCodeError(
            code="",
            study_year_code=study_year_code,
            sequence=sequence,
        )
    code = STUDENT_CODE_SEPARATOR.join(
        (
            study_year_code,
            STUDENT_CODE_MARKER,
            f"{sequence:0{STUDENT_CODE_SEQUENCE_WIDTH}d}",
        )
    )
    if len(code) > STUDENT_CODE_MAX_LENGTH:
        raise InvalidStudentCodeError(
            code=code,
            study_year_code=study_year_code,
            sequence=sequence,
        )
    return code


@dataclass(frozen=True, slots=True, kw_only=True)
class Student(BaseEntity):
    """Person receiving catechism lessons."""

    code: str
    saint_name: str | None
    first_name: str
    middle_name: str | None
    last_name: str
    gender: Gender
    date_of_birth: date | None = None
    patron_saint_day: int | None = None
    patron_saint_month: int | None = None
    address1: str | None = None
    address2: str | None = None
    parish: str | None = None
    parish_zone: str | None = None
    parish_sub_zone: str | None = None
    contacts: tuple[Contact, ...] = ()
    parent_guardians: tuple[StudentParentGuardian, ...] = ()

    @property
    def full_name(self) -> str:
        """Return the display name ordered last, middle, first."""
        parts = (self.last_name, self.middle_name, self.first_name)
        return " ".join(part.strip() for part in parts if part and part.strip())

    def update_profile(
        self,
        *,
        saint_name: str | None,
        first_name: str,
        middle_name: str | None,
        last_name: str,
        gender: Gender,
        date_of_birth: date | None,
        patron_saint_day: int | None,
        patron_saint_month: int | None,
        address1: str | None,
        address2: str | None,
        parish: str | None,
        parish_zone: str | None,
        parish_sub_zone: str | None,
        contacts: tuple[Contact, ...],
        parent_guardians: tuple[StudentParentGuardian, ...],
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this entity with updated profile sections and audit metadata."""
        validate_patron_saint_day(patron_saint_day, patron_saint_month)
        validate_contacts(contacts)
        _validate_parent_guardian_links(parent_guardians)
        return replace(
            self,
            saint_name=saint_name,
            first_name=first_name,
            middle_name=middle_name,
            last_name=last_name,
            gender=gender,
            date_of_birth=date_of_birth,
            patron_saint_day=patron_saint_day,
            patron_saint_month=patron_saint_month,
            address1=address1,
            address2=address2,
            parish=parish,
            parish_zone=parish_zone,
            parish_sub_zone=parish_sub_zone,
            contacts=contacts,
            parent_guardians=parent_guardians,
            updated_at=resolve_timestamp(at),
            updated_by=resolve_actor_code(actor_code),
        )

    def add_parent_guardian(
        self,
        *,
        link_id: uuid.UUID,
        parent_guardian_id: uuid.UUID,
        relation_id: uuid.UUID,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this student with a new active parent/guardian link."""
        if any(
            link.parent_guardian_id == parent_guardian_id
            for link in self.parent_guardians
        ):
            raise DuplicateParentGuardianLinkError(parent_guardian_id)

        timestamp = resolve_timestamp(at)
        actor = resolve_actor_code(actor_code)
        link = StudentParentGuardian(
            id=link_id,
            is_active=True,
            is_deleted=False,
            created_at=timestamp,
            updated_at=timestamp,
            created_by=actor,
            updated_by=actor,
            student_id=self.id,
            parent_guardian_id=parent_guardian_id,
            relation_id=relation_id,
        )
        return replace(
            self,
            parent_guardians=(*self.parent_guardians, link),
            updated_at=timestamp,
            updated_by=actor,
        )

    def change_parent_guardian_relation(
        self,
        *,
        link_id: uuid.UUID,
        relation_id: uuid.UUID,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this student with the given link's relation changed."""
        timestamp = resolve_timestamp(at)
        actor = resolve_actor_code(actor_code)
        found = False
        updated_links: list[StudentParentGuardian] = []
        for link in self.parent_guardians:
            if link.id != link_id:
                updated_links.append(link)
                continue
            found = True
            updated_links.append(
                replace(
                    link,
                    relation_id=relation_id,
                    relation=None,
                    updated_at=timestamp,
                    updated_by=actor,
                )
            )
        if not found:
            raise StudentParentGuardianLinkNotFoundError(link_id)
        return replace(
            self,
            parent_guardians=tuple(updated_links),
            updated_at=timestamp,
            updated_by=actor,
        )

    def remove_parent_guardian(
        self,
        *,
        link_id: uuid.UUID,
        actor_code: str | None = None,
        at: datetime | None = None,
    ) -> Self:
        """Return this student without the given parent/guardian link."""
        timestamp = resolve_timestamp(at)
        actor = resolve_actor_code(actor_code)
        remaining = tuple(link for link in self.parent_guardians if link.id != link_id)
        if len(remaining) == len(self.parent_guardians):
            raise StudentParentGuardianLinkNotFoundError(link_id)
        return replace(
            self,
            parent_guardians=remaining,
            updated_at=timestamp,
            updated_by=actor,
        )


def _validate_parent_guardian_links(
    links: tuple[StudentParentGuardian, ...],
) -> None:
    seen_parent_guardian_ids: set[uuid.UUID] = set()
    for link in links:
        if link.parent_guardian_id in seen_parent_guardian_ids:
            raise DuplicateParentGuardianLinkError(link.parent_guardian_id)
        seen_parent_guardian_ids.add(link.parent_guardian_id)
