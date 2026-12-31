"""SQLAlchemy implementation of the contact type repository."""

from __future__ import annotations

import uuid

from domain.master_data.contact_type import ContactType as ContactTypeEntity
from domain.master_data.errors import (
    ContactTypeCodeAlreadyExistsError,
    ContactTypeCodeExistsAsSoftDeletedError,
    ContactTypeNotFoundError,
)
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.master_data.contact_type import ContactType


class SqlAlchemyContactTypeRepository:
    """Read and write contact types in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(
        self,
        contact_type_id: uuid.UUID,
    ) -> ContactTypeEntity | None:
        """Return the contact type with the given id, if any."""
        row = await self._session.get(ContactType, contact_type_id)
        if row is None or row.is_deleted:
            return None
        return _to_entity(row)

    async def get_by_code(self, code: str) -> ContactTypeEntity | None:
        """Return the non-deleted contact type with the given code, if any."""
        row = await self._session.scalar(
            select(ContactType).where(
                ContactType.code == code,
                ContactType.is_deleted.is_(False),
            )
        )
        if row is None:
            return None
        return _to_entity(row)

    async def get_by_code_including_deleted(
        self,
        code: str,
    ) -> ContactTypeEntity | None:
        """Return the contact type with the given code, including deleted rows."""
        row = await self._session.scalar(
            select(ContactType).where(ContactType.code == code)
        )
        if row is None:
            return None
        return _to_entity(row)

    async def list(
        self,
        *,
        include_inactive: bool = False,
    ) -> list[ContactTypeEntity]:
        """Return contact types ordered by code."""
        statement = select(ContactType).where(ContactType.is_deleted.is_(False))
        if not include_inactive:
            statement = statement.where(ContactType.is_active.is_(True))
        statement = statement.order_by(ContactType.code)
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]

    async def add(self, entity: ContactTypeEntity) -> None:
        """Add a newly created contact type to the collection."""
        row = ContactType(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            icon_name=entity.icon_name,
            is_system=entity.is_system,
            is_active=entity.is_active,
            is_deleted=entity.is_deleted,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
        )

        try:
            async with self._session.begin_nested():
                self._session.add(row)
                await self._session.flush()
        except IntegrityError as error:
            existing = await self.get_by_code_including_deleted(entity.code)
            if existing is not None and existing.is_deleted:
                raise ContactTypeCodeExistsAsSoftDeletedError(
                    code=entity.code,
                    contact_type_name=existing.name,
                ) from error
            raise ContactTypeCodeAlreadyExistsError(entity.code) from error

    async def update(self, entity: ContactTypeEntity) -> None:
        """Persist changes made to an existing contact type."""
        row = await self._load(entity.id)
        row.name = entity.name
        row.icon_name = entity.icon_name
        row.is_active = entity.is_active
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def delete(self, entity: ContactTypeEntity) -> None:
        """Soft-delete a contact type."""
        row = await self._load(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def restore(self, entity: ContactTypeEntity) -> None:
        """Clear the soft-delete marker of a contact type."""
        row = await self._load(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def _load(self, contact_type_id: uuid.UUID) -> ContactType:
        row = await self._session.get(ContactType, contact_type_id)
        if row is None:
            raise ContactTypeNotFoundError(contact_type_id)
        return row


def _to_entity(row: ContactType) -> ContactTypeEntity:
    return ContactTypeEntity(
        id=row.id,
        code=row.code,
        name=row.name,
        icon_name=row.icon_name,
        is_system=row.is_system,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )
