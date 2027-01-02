"""Directory schema: ORM models and repositories."""

from infrastructure.persistence.directory.catechist import Catechist
from infrastructure.persistence.directory.contact import Contact
from infrastructure.persistence.directory.parent_guardian import ParentGuardian
from infrastructure.persistence.directory.parent_guardian_repository import (
    SqlAlchemyParentGuardianRepository,
)
from infrastructure.persistence.directory.repository import (
    SqlAlchemyCatechistRepository,
)
from infrastructure.persistence.directory.student import Student
from infrastructure.persistence.directory.student_code_counter import (
    StudentCodeCounter,
)
from infrastructure.persistence.directory.student_code_counter_repository import (
    SqlAlchemyStudentCodeCounterRepository,
)
from infrastructure.persistence.directory.student_parent_guardian import (
    StudentParentGuardian,
)
from infrastructure.persistence.directory.student_repository import (
    SqlAlchemyStudentRepository,
)

__all__ = [
    "Catechist",
    "Contact",
    "ParentGuardian",
    "SqlAlchemyCatechistRepository",
    "SqlAlchemyParentGuardianRepository",
    "SqlAlchemyStudentCodeCounterRepository",
    "SqlAlchemyStudentRepository",
    "Student",
    "StudentCodeCounter",
    "StudentParentGuardian",
]
