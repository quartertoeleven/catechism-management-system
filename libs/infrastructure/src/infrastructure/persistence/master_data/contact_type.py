"""ORM model for contact types."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from sqlalchemy import Boolean, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.persistence.base import BaseEntity
from infrastructure.persistence.constants import (
    CODE_MAX_LENGTH,
    ICON_NAME_MAX_LENGTH,
    MASTER_DATA_SCHEMA,
    NAME_MAX_LENGTH,
)

if TYPE_CHECKING:
    from infrastructure.persistence.directory.contact import Contact


class ContactType(BaseEntity):
    """Type of contact channel available for people."""

    __tablename__ = "contact_types"
    __table_args__: ClassVar[dict[str, str]] = {"schema": MASTER_DATA_SCHEMA}

    code: Mapped[str] = mapped_column(
        String(CODE_MAX_LENGTH), nullable=False, unique=True
    )
    name: Mapped[str] = mapped_column(String(NAME_MAX_LENGTH), nullable=False)
    icon_name: Mapped[str | None] = mapped_column(String(ICON_NAME_MAX_LENGTH))
    is_system: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )

    contacts: Mapped[list[Contact]] = relationship(back_populates="contact_type")
