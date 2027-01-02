"""Directory domain: catechists, students, guardians, and their classifications."""

from domain.directory.catechist import (
    Catechist,
    validate_catechist_code,
    validate_patron_saint_day,
)
from domain.directory.contact import Contact
from domain.directory.enums import Gender
from domain.directory.errors import (
    AvatarTooLargeError,
    CatechistAvatarNotFoundError,
    CatechistCodeAlreadyExistsError,
    CatechistContactNotFoundError,
    CatechistInactiveError,
    CatechistNotFoundError,
    ContactTypeUnavailableError,
    DuplicateCatechistContactError,
    DuplicateContactError,
    DuplicateParentGuardianLinkError,
    InvalidAvatarImageError,
    InvalidCatechistCodeError,
    InvalidContactOwnerError,
    InvalidContactPrimaryError,
    InvalidPatronSaintDayError,
    InvalidStudentCodeError,
    ParentGuardianContactNotFoundError,
    ParentGuardianNotFoundError,
    StudentContactNotFoundError,
    StudentNotFoundError,
    StudentParentGuardianLinkNotFoundError,
)
from domain.directory.parent_guardian import ParentGuardian
from domain.directory.repositories import (
    CatechistRepository,
    ParentGuardianRepository,
    StudentCodeCounterRepository,
    StudentRepository,
)
from domain.directory.student import Student, format_student_code
from domain.directory.student_parent_guardian import StudentParentGuardian

__all__ = [
    "AvatarTooLargeError",
    "Catechist",
    "CatechistAvatarNotFoundError",
    "CatechistCodeAlreadyExistsError",
    "CatechistContactNotFoundError",
    "CatechistInactiveError",
    "CatechistNotFoundError",
    "CatechistRepository",
    "Contact",
    "ContactTypeUnavailableError",
    "DuplicateCatechistContactError",
    "DuplicateContactError",
    "DuplicateParentGuardianLinkError",
    "Gender",
    "InvalidAvatarImageError",
    "InvalidCatechistCodeError",
    "InvalidContactOwnerError",
    "InvalidContactPrimaryError",
    "InvalidPatronSaintDayError",
    "InvalidStudentCodeError",
    "ParentGuardian",
    "ParentGuardianContactNotFoundError",
    "ParentGuardianNotFoundError",
    "ParentGuardianRepository",
    "Student",
    "StudentCodeCounterRepository",
    "StudentContactNotFoundError",
    "StudentNotFoundError",
    "StudentParentGuardian",
    "StudentParentGuardianLinkNotFoundError",
    "StudentRepository",
    "format_student_code",
    "validate_catechist_code",
    "validate_patron_saint_day",
]
