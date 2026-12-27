"""SQLAlchemy implementation of the grade schedule repository."""

from __future__ import annotations

import uuid
from collections.abc import Iterable

from domain.study_year.errors import GradeScheduleNotFoundError
from domain.study_year.grade_schedule import GradeSchedule as GradeScheduleEntity
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.master_data.schedule_activity_type import (
    ScheduleActivityType,
)
from infrastructure.persistence.study_year.grade_schedule import GradeSchedule


class SqlAlchemyGradeScheduleRepository:
    """Read and write grade schedules in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_grade(
        self,
        study_year_id: uuid.UUID,
        grade_id: uuid.UUID,
    ) -> list[GradeScheduleEntity]:
        """Return active schedules ordered by start time and activity type."""
        statement = (
            select(GradeSchedule)
            .join(
                ScheduleActivityType,
                GradeSchedule.schedule_activity_type_id == ScheduleActivityType.id,
            )
            .where(
                GradeSchedule.study_year_id == study_year_id,
                GradeSchedule.grade_id == grade_id,
                GradeSchedule.is_deleted.is_(False),
                GradeSchedule.is_active.is_(True),
                ScheduleActivityType.is_deleted.is_(False),
            )
            .order_by(GradeSchedule.start_at, ScheduleActivityType.name)
        )
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]

    async def list_linked_by_general_ids(
        self,
        grade_id: uuid.UUID,
        general_schedule_ids: Iterable[uuid.UUID],
    ) -> dict[uuid.UUID, GradeScheduleEntity]:
        """Return non-deleted grade schedules linked to general schedules."""
        ids = list(general_schedule_ids)
        if not ids:
            return {}

        statement = select(GradeSchedule).where(
            GradeSchedule.grade_id == grade_id,
            GradeSchedule.general_schedule_id.in_(ids),
            GradeSchedule.is_deleted.is_(False),
        )
        rows = await self._session.scalars(statement)
        return {
            row.general_schedule_id: _to_entity(row)
            for row in rows
            if row.general_schedule_id is not None
        }

    async def add(self, entity: GradeScheduleEntity) -> None:
        """Add a newly created schedule to the collection."""
        row = GradeSchedule(
            id=entity.id,
            study_year_id=entity.study_year_id,
            grade_id=entity.grade_id,
            general_schedule_id=entity.general_schedule_id,
            schedule_activity_type_id=entity.schedule_activity_type_id,
            name=entity.name,
            start_at=entity.start_at,
            end_at=entity.end_at,
            detail=entity.detail,
            is_attendance_check=entity.is_attendance_check,
            source_snapshot_at=entity.source_snapshot_at,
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

    async def list_by_general_schedule(
        self,
        study_year_id: uuid.UUID,
        general_schedule_id: uuid.UUID,
    ) -> list[GradeScheduleEntity]:
        """Return non-deleted grade schedules linked to a general schedule."""
        statement = (
            select(GradeSchedule)
            .where(
                GradeSchedule.study_year_id == study_year_id,
                GradeSchedule.general_schedule_id == general_schedule_id,
                GradeSchedule.is_deleted.is_(False),
            )
            .order_by(GradeSchedule.start_at, GradeSchedule.name)
        )
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]

    async def get(self, schedule_id: uuid.UUID) -> GradeScheduleEntity | None:
        """Return the schedule with the given id, if any."""
        row = await self._session.get(GradeSchedule, schedule_id)
        if row is None or row.is_deleted:
            return None
        return _to_entity(row)

    async def update(self, entity: GradeScheduleEntity) -> None:
        """Persist changes made to an existing schedule."""
        row = await self._load(entity.id)
        row.grade_id = entity.grade_id
        row.general_schedule_id = entity.general_schedule_id
        row.schedule_activity_type_id = entity.schedule_activity_type_id
        row.name = entity.name
        row.start_at = entity.start_at
        row.end_at = entity.end_at
        row.detail = entity.detail
        row.is_attendance_check = entity.is_attendance_check
        row.source_snapshot_at = entity.source_snapshot_at
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def delete(self, entity: GradeScheduleEntity) -> None:
        """Soft-delete an existing schedule."""
        row = await self._load(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def _load(self, schedule_id: uuid.UUID) -> GradeSchedule:
        row = await self._session.get(GradeSchedule, schedule_id)
        if row is None or row.is_deleted:
            raise GradeScheduleNotFoundError(schedule_id)
        return row


def _to_entity(row: GradeSchedule) -> GradeScheduleEntity:
    return GradeScheduleEntity(
        id=row.id,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
        study_year_id=row.study_year_id,
        grade_id=row.grade_id,
        general_schedule_id=row.general_schedule_id,
        schedule_activity_type_id=row.schedule_activity_type_id,
        name=row.name,
        start_at=row.start_at,
        end_at=row.end_at,
        detail=row.detail,
        is_attendance_check=row.is_attendance_check,
        source_snapshot_at=row.source_snapshot_at,
    )
