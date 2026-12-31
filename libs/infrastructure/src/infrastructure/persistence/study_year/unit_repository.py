"""SQLAlchemy implementation of the unit repository."""

from __future__ import annotations

import uuid
from collections import defaultdict
from collections.abc import Collection
from datetime import datetime

from domain.study_year.errors import (
    UnitCodeAlreadyExistsError,
    UnitCodeExistsAsSoftDeletedError,
    UnitNotFoundError,
)
from domain.study_year.unit import Unit as UnitEntity
from sqlalchemy import delete, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.study_year.unit import Unit, UnitCatechist


class SqlAlchemyUnitRepository:
    """Read and write units and assignments in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_grade(self, grade_id: uuid.UUID) -> list[UnitEntity]:
        """Return active units for a grade ordered by code."""
        statement = (
            select(Unit)
            .where(
                Unit.grade_id == grade_id,
                Unit.is_deleted.is_(False),
                Unit.is_active.is_(True),
            )
            .order_by(Unit.code)
        )
        rows = list(await self._session.scalars(statement))
        assignments = await self._assignments_by_unit([row.id for row in rows])
        return [_to_entity(row, assignments.get(row.id, ())) for row in rows]

    async def list_by_study_year(
        self,
        study_year_id: uuid.UUID,
    ) -> list[UnitEntity]:
        """Return active units for a study year ordered by code."""
        statement = (
            select(Unit)
            .where(
                Unit.study_year_id == study_year_id,
                Unit.is_deleted.is_(False),
                Unit.is_active.is_(True),
            )
            .order_by(Unit.code)
        )
        rows = list(await self._session.scalars(statement))
        assignments = await self._assignments_by_unit([row.id for row in rows])
        return [_to_entity(row, assignments.get(row.id, ())) for row in rows]

    async def list_assigned_in_study_year(
        self,
        *,
        catechist_ids: Collection[uuid.UUID],
        study_year_id: uuid.UUID,
    ) -> list[UnitEntity]:
        """Return active units assigned to catechists in a study year."""
        if not catechist_ids:
            return []
        assigned_unit_ids = select(UnitCatechist.unit_id).where(
            UnitCatechist.catechist_id.in_(catechist_ids)
        )
        statement = (
            select(Unit)
            .where(
                Unit.id.in_(assigned_unit_ids),
                Unit.study_year_id == study_year_id,
                Unit.is_deleted.is_(False),
                Unit.is_active.is_(True),
            )
            .order_by(Unit.code)
        )
        rows = list(await self._session.scalars(statement))
        assignments = await self._assignments_by_unit([row.id for row in rows])
        return [_to_entity(row, assignments.get(row.id, ())) for row in rows]

    async def list_assigned_catechist_ids(
        self,
        *,
        study_year_id: uuid.UUID,
    ) -> set[uuid.UUID]:
        """Return catechist ids assigned to active units in a study year."""
        statement = (
            select(UnitCatechist.catechist_id)
            .join(Unit, Unit.id == UnitCatechist.unit_id)
            .where(
                Unit.study_year_id == study_year_id,
                Unit.is_deleted.is_(False),
                Unit.is_active.is_(True),
            )
            .distinct()
        )
        return set(await self._session.scalars(statement))

    async def count_by_grade_ids(
        self,
        grade_ids: list[uuid.UUID],
    ) -> dict[uuid.UUID, int]:
        """Return active unit counts keyed by grade id."""
        if not grade_ids:
            return {}
        statement = (
            select(Unit.grade_id, func.count(Unit.id))
            .where(
                Unit.grade_id.in_(grade_ids),
                Unit.is_deleted.is_(False),
                Unit.is_active.is_(True),
            )
            .group_by(Unit.grade_id)
        )
        rows = await self._session.execute(statement)
        return {grade_id: count for grade_id, count in rows}

    async def add(self, entity: UnitEntity) -> None:
        """Add a new unit and its assignments."""
        row = Unit(
            id=entity.id,
            study_year_id=entity.study_year_id,
            grade_id=entity.grade_id,
            code=entity.code,
            name=entity.name,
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
                for catechist_id in entity.catechist_ids:
                    self._session.add(
                        UnitCatechist(
                            unit_id=entity.id,
                            catechist_id=catechist_id,
                        )
                    )
                await self._session.flush()
        except IntegrityError as error:
            existing = await self.get_by_code_including_deleted(entity.code)
            if existing is not None and existing.is_deleted:
                raise UnitCodeExistsAsSoftDeletedError(
                    code=entity.code,
                    unit_name=existing.name,
                ) from error
            raise UnitCodeAlreadyExistsError(entity.code) from error

    async def get(self, unit_id: uuid.UUID) -> UnitEntity | None:
        """Return unit with assignments, if any."""
        row = await self._session.get(Unit, unit_id)
        if row is None or row.is_deleted:
            return None
        assignments = await self._assignments_by_unit([row.id])
        return _to_entity(row, assignments.get(row.id, ()))

    async def get_by_code(self, unit_code: str) -> UnitEntity | None:
        """Return unit with assignments by code, if any."""
        statement = select(Unit).where(
            Unit.code == unit_code,
            Unit.is_deleted.is_(False),
        )
        row = await self._session.scalar(statement)
        if row is None:
            return None
        assignments = await self._assignments_by_unit([row.id])
        return _to_entity(row, assignments.get(row.id, ()))

    async def get_by_code_including_deleted(
        self,
        unit_code: str,
    ) -> UnitEntity | None:
        """Return unit with assignments by code, including soft-deleted rows."""
        statement = select(Unit).where(Unit.code == unit_code)
        row = await self._session.scalar(statement)
        if row is None:
            return None
        assignments = await self._assignments_by_unit([row.id])
        return _to_entity(row, assignments.get(row.id, ()))

    async def update(self, entity: UnitEntity) -> None:
        """Persist unit updates and replace assignment rows."""
        row = await self._load(entity.id)
        row.name = entity.name
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by

        await self._session.execute(
            delete(UnitCatechist).where(UnitCatechist.unit_id == entity.id)
        )
        for catechist_id in entity.catechist_ids:
            self._session.add(
                UnitCatechist(
                    unit_id=entity.id,
                    catechist_id=catechist_id,
                )
            )
        await self._session.flush()

    async def replace_catechist_assignments(
        self,
        *,
        study_year_id: uuid.UUID,
        catechist_id: uuid.UUID,
        unit_ids: Collection[uuid.UUID],
        updated_at: datetime,
        updated_by: str | None,
    ) -> None:
        """Replace a catechist's assignments in active study year units."""
        desired = set(unit_ids)
        scoped_unit_ids = select(Unit.id).where(
            Unit.study_year_id == study_year_id,
            Unit.is_deleted.is_(False),
            Unit.is_active.is_(True),
        )
        existing = set(
            await self._session.scalars(
                select(UnitCatechist.unit_id).where(
                    UnitCatechist.catechist_id == catechist_id,
                    UnitCatechist.unit_id.in_(scoped_unit_ids),
                )
            )
        )
        removed = existing - desired
        added = desired - existing
        if not removed and not added:
            return

        if removed:
            await self._session.execute(
                delete(UnitCatechist).where(
                    UnitCatechist.catechist_id == catechist_id,
                    UnitCatechist.unit_id.in_(removed),
                )
            )
        for unit_id in sorted(added):
            self._session.add(
                UnitCatechist(
                    unit_id=unit_id,
                    catechist_id=catechist_id,
                )
            )
        await self._session.execute(
            update(Unit)
            .where(Unit.id.in_(removed | added))
            .values(
                updated_at=updated_at,
                updated_by=updated_by,
            )
        )
        await self._session.flush()

    async def delete(self, entity: UnitEntity) -> None:
        """Soft-delete unit; keep join rows."""
        row = await self._load(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def restore(self, entity: UnitEntity) -> None:
        """Clear the soft-delete marker of a unit."""
        row = await self._session.get(Unit, entity.id)
        if row is None:
            raise UnitNotFoundError(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def _load(self, unit_id: uuid.UUID) -> Unit:
        row = await self._session.get(Unit, unit_id)
        if row is None or row.is_deleted:
            raise UnitNotFoundError(unit_id)
        return row

    async def _assignments_by_unit(
        self,
        unit_ids: list[uuid.UUID],
    ) -> dict[uuid.UUID, tuple[uuid.UUID, ...]]:
        if not unit_ids:
            return {}
        statement = select(UnitCatechist).where(UnitCatechist.unit_id.in_(unit_ids))
        grouped: dict[uuid.UUID, list[uuid.UUID]] = defaultdict(list)
        for row in await self._session.scalars(statement):
            grouped[row.unit_id].append(row.catechist_id)
        return {
            unit_id: tuple(sorted(catechist_ids))
            for unit_id, catechist_ids in grouped.items()
        }


def _to_entity(
    row: Unit,
    catechist_ids: tuple[uuid.UUID, ...],
) -> UnitEntity:
    return UnitEntity(
        id=row.id,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
        study_year_id=row.study_year_id,
        grade_id=row.grade_id,
        code=row.code,
        name=row.name,
        catechist_ids=catechist_ids,
    )
