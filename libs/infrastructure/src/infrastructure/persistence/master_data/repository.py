"""SQLAlchemy implementation of the schedule activity type repository."""

from __future__ import annotations

import uuid

from domain.master_data.errors import (
    ScheduleActivityTypeCodeAlreadyExistsError,
    ScheduleActivityTypeCodeExistsAsSoftDeletedError,
    ScheduleActivityTypeNotFoundError,
)
from domain.master_data.schedule_activity_type import (
    ScheduleActivityType as ScheduleActivityTypeEntity,
)
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.master_data.schedule_activity_type import (
    ScheduleActivityType,
)


class SqlAlchemyScheduleActivityTypeRepository:
    """Read and write schedule activity types in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(
        self,
        activity_type_id: uuid.UUID,
    ) -> ScheduleActivityTypeEntity | None:
        """Return the activity type with the given id, if any."""
        row = await self._session.get(ScheduleActivityType, activity_type_id)
        if row is None or row.is_deleted:
            return None
        return _to_entity(row)

    async def get_by_code(
        self,
        code: str,
    ) -> ScheduleActivityTypeEntity | None:
        """Return the activity type with the given code, if any."""
        row = await self._session.scalar(
            select(ScheduleActivityType).where(
                ScheduleActivityType.code == code,
                ScheduleActivityType.is_deleted.is_(False),
            )
        )
        if row is None:
            return None
        return _to_entity(row)

    async def get_by_code_including_deleted(
        self,
        code: str,
    ) -> ScheduleActivityTypeEntity | None:
        """Return the activity type with the given code, including deleted rows."""
        row = await self._session.scalar(
            select(ScheduleActivityType).where(ScheduleActivityType.code == code)
        )
        if row is None:
            return None
        return _to_entity(row)

    async def list(
        self,
        *,
        include_inactive: bool = False,
    ) -> list[ScheduleActivityTypeEntity]:
        """Return activity types ordered by code."""
        statement = select(ScheduleActivityType).where(
            ScheduleActivityType.is_deleted.is_(False)
        )
        if not include_inactive:
            statement = statement.where(ScheduleActivityType.is_active.is_(True))
        statement = statement.order_by(ScheduleActivityType.code)
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]

    async def add(self, entity: ScheduleActivityTypeEntity) -> None:
        """Add a newly created activity type to the collection."""
        row = ScheduleActivityType(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            color=entity.color,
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
                raise ScheduleActivityTypeCodeExistsAsSoftDeletedError(
                    code=entity.code,
                    activity_type_name=existing.name,
                ) from error
            raise ScheduleActivityTypeCodeAlreadyExistsError(entity.code) from error

    async def update(self, entity: ScheduleActivityTypeEntity) -> None:
        """Persist changes made to an existing activity type."""
        row = await self._load(entity.id)
        row.name = entity.name
        row.color = entity.color
        row.is_active = entity.is_active
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def delete(self, entity: ScheduleActivityTypeEntity) -> None:
        """Soft-delete an activity type."""
        row = await self._load(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def restore(self, entity: ScheduleActivityTypeEntity) -> None:
        """Clear the soft-delete marker of an activity type."""
        row = await self._load(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def _load(self, activity_type_id: uuid.UUID) -> ScheduleActivityType:
        row = await self._session.get(ScheduleActivityType, activity_type_id)
        if row is None:
            raise ScheduleActivityTypeNotFoundError(activity_type_id)
        return row


def _to_entity(row: ScheduleActivityType) -> ScheduleActivityTypeEntity:
    return ScheduleActivityTypeEntity(
        id=row.id,
        code=row.code,
        name=row.name,
        color=row.color,
        is_system=row.is_system,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )
