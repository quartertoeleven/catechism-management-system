"""ORM model for student code sequence counters."""

from __future__ import annotations

import uuid
from typing import ClassVar

from sqlalchemy import CheckConstraint, ForeignKey, Integer, text
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.persistence.base import Base
from infrastructure.persistence.constants import DIRECTORY_SCHEMA, MASTER_DATA_SCHEMA


class StudentCodeCounter(Base):
    """Last allocated student sequence number for a study year."""

    __tablename__ = "student_code_counters"
    __table_args__: ClassVar[tuple[CheckConstraint, dict[str, str]]] = (
        CheckConstraint("last_sequence >= 0", name="last_sequence_nonnegative"),
        {"schema": DIRECTORY_SCHEMA},
    )

    study_year_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey(
            f"{MASTER_DATA_SCHEMA}.study_years.id",
            ondelete="RESTRICT",
        ),
        primary_key=True,
    )
    last_sequence: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default=text("0"),
    )
