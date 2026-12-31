"""Response models for the list contact types query."""

from collections.abc import Iterable
from typing import Self

from pydantic import BaseModel

from application.master_data.contact_type_responses import ContactTypeResponse
from application.master_data.contact_type_views import ContactTypeView


class ContactTypeListResponse(BaseModel):
    """Collection of contact types."""

    items: list[ContactTypeResponse]

    @classmethod
    def from_views(cls, views: Iterable[ContactTypeView]) -> Self:
        """Build a list response from use-case views."""
        return cls(items=[ContactTypeResponse.from_view(view) for view in views])
