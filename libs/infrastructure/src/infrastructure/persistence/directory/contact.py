"""ORM model for contacts."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, ClassVar

from sqlalchemy import Boolean, ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.persistence.base import BaseEntity
from infrastructure.persistence.constants import (
    CONTACT_VALUE_MAX_LENGTH,
    DIRECTORY_SCHEMA,
    MASTER_DATA_SCHEMA,
)

if TYPE_CHECKING:
    from infrastructure.persistence.directory.catechist import Catechist
    from infrastructure.persistence.master_data.contact_type import ContactType


class Contact(BaseEntity):
    """Contact channel belonging to a person."""

    __tablename__ = "contacts"
    __table_args__: ClassVar[tuple[Index, dict[str, str]]] = (
        Index(
            "uq_contacts_primary_per_catechist",
            "catechist_id",
            unique=True,
            postgresql_where=text("is_primary AND NOT is_deleted"),
        ),
        {"schema": DIRECTORY_SCHEMA},
    )

    catechist_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{DIRECTORY_SCHEMA}.catechists.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )
    contact_type_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{MASTER_DATA_SCHEMA}.contact_types.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )
    value: Mapped[str] = mapped_column(String(CONTACT_VALUE_MAX_LENGTH), nullable=False)
    is_primary: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )

    catechist: Mapped[Catechist] = relationship(back_populates="contacts")
    contact_type: Mapped[ContactType] = relationship(back_populates="contacts")
