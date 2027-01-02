"""SQLAlchemy implementation of the parent guardian relation repository."""

from __future__ import annotations

import uuid

from domain.master_data.errors import ParentGuardianRelationNotFoundError
from domain.master_data.parent_guardian_relation import (
    ParentGuardianRelation as ParentGuardianRelationEntity,
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.master_data.parent_guardian_relation import (
    ParentGuardianRelation,
)


class SqlAlchemyParentGuardianRelationRepository:
    """Read and write parent guardian relations in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(
        self,
        relation_id: uuid.UUID,
    ) -> ParentGuardianRelationEntity | None:
        """Return the relation with the given id, if any."""
        row = await self._session.get(ParentGuardianRelation, relation_id)
        if row is None or row.is_deleted:
            return None
        return _to_entity(row)

    async def get_by_code(
        self,
        code: str,
    ) -> ParentGuardianRelationEntity | None:
        """Return the non-deleted relation with the given code, if any."""
        row = await self._session.scalar(
            select(ParentGuardianRelation).where(
                ParentGuardianRelation.code == code,
                ParentGuardianRelation.is_deleted.is_(False),
            )
        )
        if row is None:
            return None
        return _to_entity(row)

    async def list(
        self,
        *,
        include_inactive: bool = False,
    ) -> list[ParentGuardianRelationEntity]:
        """Return relations ordered by code."""
        statement = select(ParentGuardianRelation).where(
            ParentGuardianRelation.is_deleted.is_(False)
        )
        if not include_inactive:
            statement = statement.where(ParentGuardianRelation.is_active.is_(True))
        statement = statement.order_by(ParentGuardianRelation.code)
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]

    async def add(self, entity: ParentGuardianRelationEntity) -> None:
        """Add a newly created relation."""
        self._session.add(
            ParentGuardianRelation(
                id=entity.id,
                code=entity.code,
                name=entity.name,
                is_system=entity.is_system,
                is_active=entity.is_active,
                is_deleted=entity.is_deleted,
                created_at=entity.created_at,
                updated_at=entity.updated_at,
                created_by=entity.created_by,
                updated_by=entity.updated_by,
            )
        )
        await self._session.flush()

    async def update(self, entity: ParentGuardianRelationEntity) -> None:
        """Persist changes made to an existing relation."""
        row = await self._session.get(ParentGuardianRelation, entity.id)
        if row is None or row.is_deleted:
            raise ParentGuardianRelationNotFoundError(entity.id)
        row.name = entity.name
        row.is_system = entity.is_system
        row.is_active = entity.is_active
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()


def _to_entity(
    row: ParentGuardianRelation,
) -> ParentGuardianRelationEntity:
    return ParentGuardianRelationEntity(
        id=row.id,
        code=row.code,
        name=row.name,
        is_system=row.is_system,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )
