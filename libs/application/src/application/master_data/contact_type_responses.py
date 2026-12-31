"""Response models for contact type use cases."""

import uuid
from typing import Self

from pydantic import BaseModel

from application.master_data.contact_type_views import ContactTypeView


class ContactTypeResponse(BaseModel):
    """Contact type returned by the API."""

    id: uuid.UUID
    code: str
    name: str
    icon_name: str | None = None
    is_system: bool
    is_active: bool

    @classmethod
    def from_view(cls, view: ContactTypeView) -> Self:
        """Build a response from a use-case view."""
        return cls(
            id=view.id,
            code=view.code,
            name=view.name,
            icon_name=view.icon_name,
            is_system=view.is_system,
            is_active=view.is_active,
        )
