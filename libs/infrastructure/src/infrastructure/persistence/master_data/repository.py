"""SQLAlchemy implementation of the schedule activity type repository."""

from __future__ import annotations

import uuid

from domain.master_data.schedule_activity_type import (
    ScheduleActivityType as ScheduleActivityTypeEntity,
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.master_data.schedule_activity_type import (
    ScheduleActivityType,
)


class SqlAlchemyScheduleActivityTypeRepository:
    """Read schedule activity types from PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(
        self,
        activity_type_id: uuid.UUID,
    ) -> ScheduleActivityTypeEntity | None:
        """Return the activity type with the given id, if any."""
        row = await self._session.get(ScheduleActivityType, activity_type_id)
        if row is None:
            return None
        return _to_entity(row)

    async def list(
        self,
        *,
        include_inactive: bool = False,
    ) -> list[ScheduleActivityTypeEntity]:
        """Return activity types ordered by code."""
        statement = select(ScheduleActivityType)
        if not include_inactive:
            statement = statement.where(ScheduleActivityType.is_active.is_(True))
        statement = statement.order_by(ScheduleActivityType.code)
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]


def _to_entity(row: ScheduleActivityType) -> ScheduleActivityTypeEntity:
    return ScheduleActivityTypeEntity(
        id=row.id,
        code=row.code,
        name=row.name,
        color=row.color,
        is_system=row.is_system,
        is_active=row.is_active,
    )
