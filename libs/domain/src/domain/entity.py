"""Shared domain entity base class."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True, kw_only=True)
class Entity:
    """Common identity and audit fields shared by every persisted entity."""

    id: uuid.UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime
    created_by: str | None
    updated_by: str | None
