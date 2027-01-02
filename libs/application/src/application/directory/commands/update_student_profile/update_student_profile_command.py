"""Command updating every editable section of a student profile."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import date

from cqrs import Request, Response
from domain.directory.enums import Gender

from application.directory.student_views import StudentProfileView


@dataclass(frozen=True, slots=True)
class StudentPersonalUpdate:
    """Personal section values in a profile update."""

    saint_name: str | None
    last_name: str
    middle_name: str | None
    first_name: str
    gender: Gender
    date_of_birth: date | None
    patron_saint_day: int | None
    patron_saint_month: int | None


@dataclass(frozen=True, slots=True)
class StudentContactUpdate:
    """Contact entry values in a profile update."""

    id: uuid.UUID | None
    contact_type_id: uuid.UUID
    value: str
    is_primary: bool
    note: str | None


@dataclass(frozen=True, slots=True)
class StudentContactSectionUpdate:
    """Contact section values in a profile update."""

    address1: str | None
    address2: str | None
    contacts: tuple[StudentContactUpdate, ...]


@dataclass(frozen=True, slots=True)
class StudentParishUpdate:
    """Parish section values in a profile update."""

    parish: str | None
    parish_zone: str | None
    parish_sub_zone: str | None


class UpdateStudentProfileResult(Response):
    """Student profile updated by the command."""

    item: StudentProfileView


class UpdateStudentProfileCommand(Request[UpdateStudentProfileResult]):
    """Ask to update all student profile sections."""

    student_code: str
    personal: StudentPersonalUpdate
    parish: StudentParishUpdate
    contact: StudentContactSectionUpdate
