"""SQLAlchemy implementation of the general schedule repository."""

from __future__ import annotations

import uuid

from domain.study_year.general_schedule import GeneralSchedule as GeneralScheduleEntity
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.master_data.schedule_activity_type import (
    ScheduleActivityType,
)
from infrastructure.persistence.study_year.general_schedule import GeneralSchedule


class SqlAlchemyGeneralScheduleRepository:
    """Read and write general schedules in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_study_year(
        self,
        study_year_id: uuid.UUID,
    ) -> list[GeneralScheduleEntity]:
        """Return active schedules ordered by start time and activity type."""
        statement = (
            select(GeneralSchedule)
            .join(
                ScheduleActivityType,
                GeneralSchedule.schedule_activity_type_id == ScheduleActivityType.id,
            )
            .where(
                GeneralSchedule.study_year_id == study_year_id,
                GeneralSchedule.is_deleted.is_(False),
                GeneralSchedule.is_active.is_(True),
                ScheduleActivityType.is_deleted.is_(False),
            )
            .order_by(GeneralSchedule.start_at, ScheduleActivityType.name)
        )
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]


def _to_entity(row: GeneralSchedule) -> GeneralScheduleEntity:
    return GeneralScheduleEntity(
        id=row.id,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
        study_year_id=row.study_year_id,
        schedule_activity_type_id=row.schedule_activity_type_id,
        name=row.name,
        start_at=row.start_at,
        end_at=row.end_at,
        detail=row.detail,
        is_attendance_check=row.is_attendance_check,
    )
