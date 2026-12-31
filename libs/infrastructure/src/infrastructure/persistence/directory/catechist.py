"""ORM model for catechists."""

from __future__ import annotations

import uuid
from datetime import date
from typing import TYPE_CHECKING, ClassVar

from domain.directory.enums import Gender
from sqlalchemy import (
    CheckConstraint,
    Date,
    Enum,
    ForeignKey,
    LargeBinary,
    SmallInteger,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.persistence.base import BaseEntity
from infrastructure.persistence.constants import (
    ADDRESS_MAX_LENGTH,
    CODE_MAX_LENGTH,
    DIRECTORY_SCHEMA,
    GENDER_ENUM_NAME,
    MASTER_DATA_SCHEMA,
    NAME_MAX_LENGTH,
)

if TYPE_CHECKING:
    from infrastructure.persistence.directory.contact import Contact
    from infrastructure.persistence.master_data.catechist_title import (
        CatechistTitle,
    )


class Catechist(BaseEntity):
    """Person who teaches catechism."""

    __tablename__ = "catechists"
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
        String(CODE_MAX_LENGTH), nullable=False, unique=True
    )
    title_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{MASTER_DATA_SCHEMA}.catechist_titles.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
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
    baptism_date: Mapped[date | None] = mapped_column(Date)
    confirmation_date: Mapped[date | None] = mapped_column(Date)
    catechism_graduation_date: Mapped[date | None] = mapped_column(Date)
    catechist_promise_date: Mapped[date | None] = mapped_column(Date)
    avatar_data: Mapped[bytes | None] = mapped_column(
        LargeBinary,
        deferred=True,
    )

    title: Mapped[CatechistTitle] = relationship(back_populates="catechists")
    contacts: Mapped[list[Contact]] = relationship(back_populates="catechist")

    # TODO: add once `Unit` and `study_year.unit_catechists` exist:
    # units: Mapped[list[Unit]] = relationship(
    #     secondary="study_year.unit_catechists",
    #     back_populates="catechists",
    # )
