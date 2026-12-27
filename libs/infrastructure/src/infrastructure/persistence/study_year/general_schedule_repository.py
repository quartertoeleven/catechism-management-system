"""SQLAlchemy implementation of the general schedule repository."""

from __future__ import annotations

import uuid

from domain.study_year.errors import GeneralScheduleNotFoundError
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

    async def add(self, entity: GeneralScheduleEntity) -> None:
        """Add a newly created schedule to the collection."""
        row = GeneralSchedule(
            id=entity.id,
            study_year_id=entity.study_year_id,
            schedule_activity_type_id=entity.schedule_activity_type_id,
            name=entity.name,
            start_at=entity.start_at,
            end_at=entity.end_at,
            detail=entity.detail,
            is_attendance_check=entity.is_attendance_check,
            is_active=entity.is_active,
            is_deleted=entity.is_deleted,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
        )

        async with self._session.begin_nested():
            self._session.add(row)
            await self._session.flush()

    async def get(self, schedule_id: uuid.UUID) -> GeneralScheduleEntity | None:
        """Return the schedule with the given id, if any."""
        row = await self._session.get(GeneralSchedule, schedule_id)
        if row is None or row.is_deleted:
            return None
        return _to_entity(row)

    async def update(self, entity: GeneralScheduleEntity) -> None:
        """Persist changes made to an existing schedule."""
        row = await self._load(entity.id)
        row.schedule_activity_type_id = entity.schedule_activity_type_id
        row.name = entity.name
        row.start_at = entity.start_at
        row.end_at = entity.end_at
        row.detail = entity.detail
        row.is_attendance_check = entity.is_attendance_check
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def delete(self, entity: GeneralScheduleEntity) -> None:
        """Soft-delete an existing schedule."""
        row = await self._load(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def _load(self, schedule_id: uuid.UUID) -> GeneralSchedule:
        row = await self._session.get(GeneralSchedule, schedule_id)
        if row is None or row.is_deleted:
            raise GeneralScheduleNotFoundError(schedule_id)
        return row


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
