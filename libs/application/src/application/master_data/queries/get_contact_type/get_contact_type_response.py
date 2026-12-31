"""Response model for the get contact type query."""

import uuid
from datetime import datetime
from typing import Self

from pydantic import BaseModel

from application.master_data.contact_type_views import ContactTypeDetailView


class ContactTypeDetailResponse(BaseModel):
    """Contact type detail returned by the API."""

    id: uuid.UUID
    code: str
    name: str
    icon_name: str | None = None
    is_system: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime
    created_by: str | None = None
    updated_by: str | None = None
    created_by_name: str | None = None
    updated_by_name: str | None = None

    @classmethod
    def from_view(cls, view: ContactTypeDetailView) -> Self:
        """Build a detail response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
            icon_name=view.icon_name,
            is_system=view.is_system,
            is_active=view.is_active,
            created_at=view.created_at,
            updated_at=view.updated_at,
            created_by=view.created_by,
            updated_by=view.updated_by,
            created_by_name=view.created_by_name,
            updated_by_name=view.updated_by_name,
        )
