"""ORM model for students."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, ClassVar

from domain.directory.enums import Gender
from sqlalchemy import CheckConstraint, Date, Enum, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.persistence.base import BaseEntity
from infrastructure.persistence.constants import (
    ADDRESS_MAX_LENGTH,
    DIRECTORY_SCHEMA,
    GENDER_ENUM_NAME,
    NAME_MAX_LENGTH,
    PARISH_MAX_LENGTH,
    STUDENT_CODE_MAX_LENGTH,
)

if TYPE_CHECKING:
    from infrastructure.persistence.directory.contact import Contact
    from infrastructure.persistence.directory.student_parent_guardian import (
        StudentParentGuardian,
    )


class Student(BaseEntity):
    """Person receiving catechism lessons."""

    __tablename__ = "students"
    __table_args__: ClassVar[
        tuple[CheckConstraint, ...] | tuple[CheckConstraint, dict[str, str]]
    ] = (
        CheckConstraint(
            "patron_saint_day IS NULL OR patron_saint_day BETWEEN 1 AND 31",
            name="patron_saint_day_range",
        ),
        CheckConstraint(
            "patron_saint_month IS NULL OR patron_saint_month BETWEEN 1 AND 12",
            name="patron_saint_month_range",
        ),
        CheckConstraint(
            "(patron_saint_day IS NULL) = (patron_saint_month IS NULL)",
            name="patron_saint_day_month_pair",
        ),
        {"schema": DIRECTORY_SCHEMA},
    )

    code: Mapped[str] = mapped_column(
        String(STUDENT_CODE_MAX_LENGTH), nullable=False, unique=True
    )
    saint_name: Mapped[str | None] = mapped_column(String(NAME_MAX_LENGTH))
    first_name: Mapped[str] = mapped_column(String(NAME_MAX_LENGTH), nullable=False)
    middle_name: Mapped[str | None] = mapped_column(String(NAME_MAX_LENGTH))
    last_name: Mapped[str] = mapped_column(String(NAME_MAX_LENGTH), nullable=False)
    gender: Mapped[Gender] = mapped_column(
        Enum(Gender, name=GENDER_ENUM_NAME, schema=DIRECTORY_SCHEMA),
        nullable=False,
    )
    date_of_birth: Mapped[date | None] = mapped_column(Date)
    patron_saint_day: Mapped[int | None] = mapped_column(SmallInteger)
    patron_saint_month: Mapped[int | None] = mapped_column(SmallInteger)
    address1: Mapped[str | None] = mapped_column(String(ADDRESS_MAX_LENGTH))
    address2: Mapped[str | None] = mapped_column(String(ADDRESS_MAX_LENGTH))
    parish: Mapped[str | None] = mapped_column(String(PARISH_MAX_LENGTH))
    parish_zone: Mapped[str | None] = mapped_column(String(PARISH_MAX_LENGTH))
    parish_sub_zone: Mapped[str | None] = mapped_column(String(PARISH_MAX_LENGTH))

    contacts: Mapped[list[Contact]] = relationship(back_populates="student")
    parent_guardians: Mapped[list[StudentParentGuardian]] = relationship(
        back_populates="student"
    )
