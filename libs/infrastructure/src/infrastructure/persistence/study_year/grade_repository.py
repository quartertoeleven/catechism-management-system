"""SQLAlchemy implementation of the grade repository."""

from __future__ import annotations

import uuid

from domain.study_year.errors import (
    GradeCodeAlreadyExistsError,
    GradeCodeExistsAsSoftDeletedError,
    GradeNotFoundError,
)
from domain.study_year.grade import Grade as GradeEntity
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.study_year.grade import Grade


class SqlAlchemyGradeRepository:
    """Read and write grades in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_study_year(
        self,
        study_year_id: uuid.UUID,
    ) -> list[GradeEntity]:
        """Return non-deleted grades for a study year ordered by code."""
        statement = (
            select(Grade)
            .where(
                Grade.study_year_id == study_year_id,
                Grade.is_deleted.is_(False),
            )
            .order_by(Grade.code)
        )
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]

    async def add(self, entity: GradeEntity) -> None:
        """Add a newly created grade to the collection."""
        row = Grade(
            id=entity.id,
            study_year_id=entity.study_year_id,
            code=entity.code,
            name=entity.name,
            leader_catechist_id=entity.leader_catechist_id,
            vice_leader_catechist_id=entity.vice_leader_catechist_id,
            secretary_catechist_id=entity.secretary_catechist_id,
            treasurer_catechist_id=entity.treasurer_catechist_id,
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
            if (
                existing is not None
                and existing.is_deleted
                and existing.study_year_id == entity.study_year_id
            ):
                raise GradeCodeExistsAsSoftDeletedError(
                    code=entity.code,
                    grade_name=existing.name,
                ) from error
            raise GradeCodeAlreadyExistsError(entity.code) from error

    async def get(self, grade_id: uuid.UUID) -> GradeEntity | None:
        """Return the grade with the given id, if any."""
        row = await self._session.get(Grade, grade_id)
        if row is None or row.is_deleted:
            return None
        return _to_entity(row)

    async def get_by_code(self, grade_code: str) -> GradeEntity | None:
        """Return the grade with the given code, if any."""
        statement = select(Grade).where(
            Grade.code == grade_code,
            Grade.is_deleted.is_(False),
        )
        row = await self._session.scalar(statement)
        if row is None:
            return None
        return _to_entity(row)

    async def get_by_code_including_deleted(
        self,
        grade_code: str,
    ) -> GradeEntity | None:
        """Return the grade with the given code, including soft-deleted rows."""
        row = await self._session.scalar(select(Grade).where(Grade.code == grade_code))
        if row is None:
            return None
        return _to_entity(row)

    async def update(self, entity: GradeEntity) -> None:
        """Persist changes made to an existing grade."""
        row = await self._load(entity.id)
        row.name = entity.name
        row.leader_catechist_id = entity.leader_catechist_id
        row.vice_leader_catechist_id = entity.vice_leader_catechist_id
        row.secretary_catechist_id = entity.secretary_catechist_id
        row.treasurer_catechist_id = entity.treasurer_catechist_id
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def delete(self, entity: GradeEntity) -> None:
        """Soft-delete an existing grade."""
        row = await self._load(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def restore(self, entity: GradeEntity) -> None:
        """Clear the soft-delete marker of a grade."""
        row = await self._session.get(Grade, entity.id)
        if row is None:
            raise GradeNotFoundError(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def _load(self, grade_id: uuid.UUID) -> Grade:
        row = await self._session.get(Grade, grade_id)
        if row is None or row.is_deleted:
            raise GradeNotFoundError(grade_id)
        return row


def _to_entity(row: Grade) -> GradeEntity:
    return GradeEntity(
        id=row.id,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
        study_year_id=row.study_year_id,
        code=row.code,
        name=row.name,
        leader_catechist_id=row.leader_catechist_id,
        vice_leader_catechist_id=row.vice_leader_catechist_id,
        secretary_catechist_id=row.secretary_catechist_id,
        treasurer_catechist_id=row.treasurer_catechist_id,
    )
