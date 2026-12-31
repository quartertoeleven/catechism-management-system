"""Contact type repository port."""

from __future__ import annotations

import uuid
from typing import Protocol

from domain.master_data.contact_type import ContactType


class ContactTypeRepository(Protocol):
    """Read and write contact types."""

    async def get(self, contact_type_id: uuid.UUID) -> ContactType | None:
        """Return the contact type with the given id, if any."""
        ...

    async def get_by_code(self, code: str) -> ContactType | None:
        """Return the non-deleted contact type with the given code, if any."""
        ...

    async def get_by_code_including_deleted(
        self,
        code: str,
    ) -> ContactType | None:
        """Return the contact type with the given code, including deleted ones."""
        ...

    async def list(
        self,
        *,
        include_inactive: bool = False,
    ) -> list[ContactType]:
        """Return contact types ordered by code."""
        ...

    async def add(self, entity: ContactType) -> None:
        """Add a newly created contact type to the collection."""
        ...

    async def update(self, entity: ContactType) -> None:
        """Persist changes made to an existing contact type."""
        ...

    async def delete(self, entity: ContactType) -> None:
        """Soft-delete a contact type."""
        ...

    async def restore(self, entity: ContactType) -> None:
        """Clear the soft-delete marker of a contact type."""
        ...
