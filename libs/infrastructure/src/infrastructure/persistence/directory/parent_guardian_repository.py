"""SQLAlchemy implementation of the parent guardian repository."""

from __future__ import annotations

import uuid
from datetime import datetime

from domain.directory.contact import Contact as ContactEntity
from domain.directory.errors import ParentGuardianNotFoundError
from domain.directory.parent_guardian import ParentGuardian as ParentGuardianEntity
from sqlalchemy import ColumnElement, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from infrastructure.persistence.directory.contact import Contact
from infrastructure.persistence.directory.mapping import to_parent_guardian_entity
from infrastructure.persistence.directory.parent_guardian import ParentGuardian


class SqlAlchemyParentGuardianRepository:
    """Read and write parent guardians in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(
        self,
        parent_guardian_id: uuid.UUID,
    ) -> ParentGuardianEntity | None:
        """Return the parent guardian with the given id, if any."""
        row = await self._session.scalar(
            select(ParentGuardian)
            .options(
                selectinload(ParentGuardian.contacts).selectinload(Contact.contact_type)
            )
            .where(ParentGuardian.id == parent_guardian_id)
        )
        if row is None or row.is_deleted:
            return None
        return to_parent_guardian_entity(row)

    async def list(
        self,
        *,
        query: str | None = None,
        limit: int,
        offset: int = 0,
    ) -> list[ParentGuardianEntity]:
        """Return one filtered page of parent guardians ordered by name."""
        conditions = _filter_conditions(query=query)
        statement = (
            select(ParentGuardian)
            .options(
                selectinload(ParentGuardian.contacts).selectinload(Contact.contact_type)
            )
            .where(*conditions)
            .order_by(ParentGuardian.full_name, ParentGuardian.id)
            .limit(limit)
            .offset(offset)
        )
        rows = await self._session.scalars(statement)
        return [to_parent_guardian_entity(row) for row in rows]

    async def count(self, *, query: str | None = None) -> int:
        """Return the number of parent guardians matching the filters."""
        conditions = _filter_conditions(query=query)
        statement = select(func.count()).select_from(ParentGuardian).where(*conditions)
        return await self._session.scalar(statement) or 0

    async def add(self, entity: ParentGuardianEntity) -> None:
        """Add a newly created parent guardian and contacts."""
        row = ParentGuardian(
            id=entity.id,
            saint_name=entity.saint_name,
            full_name=entity.full_name,
            job=entity.job,
            note=entity.note,
            is_active=entity.is_active,
            is_deleted=entity.is_deleted,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
        )
        self._session.add(row)
        for contact in entity.contacts:
            self._session.add(_contact_row(contact, parent_guardian_id=entity.id))
        await self._session.flush()

    async def update(self, entity: ParentGuardianEntity) -> None:
        """Persist profile fields and contacts of an existing parent guardian."""
        row = await self._load(entity.id)
        row.saint_name = entity.saint_name
        row.full_name = entity.full_name
        row.job = entity.job
        row.note = entity.note
        row.is_active = entity.is_active
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._reconcile_contacts(
            entity.id,
            entity.contacts,
            updated_at=entity.updated_at,
            updated_by=entity.updated_by,
        )
        await self._session.flush()

    async def _load(self, parent_guardian_id: uuid.UUID) -> ParentGuardian:
        row = await self._session.get(ParentGuardian, parent_guardian_id)
        if row is None or row.is_deleted:
            raise ParentGuardianNotFoundError(parent_guardian_id)
        return row

    async def _reconcile_contacts(
        self,
        parent_guardian_id: uuid.UUID,
        contacts: tuple[ContactEntity, ...],
        *,
        updated_at: datetime,
        updated_by: str | None,
    ) -> None:
        existing_rows = list(
            await self._session.scalars(
                select(Contact).where(
                    Contact.parent_guardian_id == parent_guardian_id,
                    Contact.is_deleted.is_(False),
                )
            )
        )
        existing_by_id = {contact.id: contact for contact in existing_rows}
        incoming_ids = {contact.id for contact in contacts}

        for contact_row in existing_rows:
            contact_row.is_primary = False
            if contact_row.id not in incoming_ids:
                contact_row.is_deleted = True
                contact_row.updated_at = updated_at
                contact_row.updated_by = updated_by

        # Clear current primaries before assigning a possibly different one to
        # satisfy the partial unique index during the flush.
        await self._session.flush()

        for contact in contacts:
            contact_row = existing_by_id.get(contact.id)
            if contact_row is None:
                self._session.add(
                    _contact_row(contact, parent_guardian_id=parent_guardian_id)
                )
                continue
            contact_row.contact_type_id = contact.contact_type_id
            contact_row.value = contact.value
            contact_row.is_primary = contact.is_primary
            contact_row.note = contact.note
            contact_row.updated_at = contact.updated_at
            contact_row.updated_by = contact.updated_by

        await self._session.flush()


def _contact_row(
    contact: ContactEntity,
    *,
    parent_guardian_id: uuid.UUID,
) -> Contact:
    return Contact(
        id=contact.id,
        catechist_id=None,
        student_id=None,
        parent_guardian_id=parent_guardian_id,
        contact_type_id=contact.contact_type_id,
        value=contact.value,
        is_primary=contact.is_primary,
        note=contact.note,
        is_active=contact.is_active,
        is_deleted=contact.is_deleted,
        created_at=contact.created_at,
        updated_at=contact.updated_at,
        created_by=contact.created_by,
        updated_by=contact.updated_by,
    )


def _filter_conditions(*, query: str | None) -> list[ColumnElement[bool]]:
    conditions: list[ColumnElement[bool]] = [
        ParentGuardian.is_deleted.is_(False),
        ParentGuardian.is_active.is_(True),
    ]
    if query is not None:
        term = query.strip()
        if term:
            pattern = f"%{_escape_like(term)}%"
            full_name = func.unaccent(ParentGuardian.full_name)
            saint_name = func.unaccent(func.coalesce(ParentGuardian.saint_name, ""))
            conditions.append(
                or_(
                    full_name.ilike(func.unaccent(pattern), escape="\\"),
                    saint_name.ilike(func.unaccent(pattern), escape="\\"),
                )
            )
    return conditions


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
