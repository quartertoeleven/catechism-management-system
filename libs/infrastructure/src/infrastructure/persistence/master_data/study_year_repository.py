"""SQLAlchemy implementation of the study year repository."""

from __future__ import annotations

import uuid

from domain.master_data.errors import (
    StudyYearCodeAlreadyExistsError,
    StudyYearCodeExistsAsSoftDeletedError,
    StudyYearNotFoundError,
)
from domain.master_data.study_year import StudyYear as StudyYearEntity
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.master_data.study_year import StudyYear


class SqlAlchemyStudyYearRepository:
    """Read and write study years in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, study_year_id: uuid.UUID) -> StudyYearEntity | None:
        """Return the study year with the given id, if any."""
        row = await self._session.get(StudyYear, study_year_id)
        if row is None or row.is_deleted:
            return None
        return _to_entity(row)

    async def get_by_code(self, code: str) -> StudyYearEntity | None:
        """Return the study year with the given code, if any."""
        row = await self._session.scalar(
            select(StudyYear).where(
                StudyYear.code == code,
                StudyYear.is_deleted.is_(False),
            )
        )
        if row is None:
            return None
        return _to_entity(row)

    async def get_by_code_including_deleted(
        self,
        code: str,
    ) -> StudyYearEntity | None:
        """Return the study year with the given code, including deleted rows."""
        row = await self._session.scalar(
            select(StudyYear).where(StudyYear.code == code)
        )
        if row is None:
            return None
        return _to_entity(row)

    async def get_current(self) -> StudyYearEntity | None:
        """Return the current study year, if any."""
        row = await self._session.scalar(
            select(StudyYear).where(
                StudyYear.is_current.is_(True),
                StudyYear.is_deleted.is_(False),
            )
        )
        if row is None:
            return None
        return _to_entity(row)

    async def list(
        self,
        *,
        include_inactive: bool = False,
    ) -> list[StudyYearEntity]:
        """Return study years ordered by id descending."""
        statement = select(StudyYear).where(StudyYear.is_deleted.is_(False))
        if not include_inactive:
            statement = statement.where(StudyYear.is_active.is_(True))
        statement = statement.order_by(StudyYear.id.desc())
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]

    async def add(self, entity: StudyYearEntity) -> None:
        """Add a newly created study year to the collection."""
        row = StudyYear(
            id=entity.id,
            code=entity.code,
            name=entity.name,
            is_current=entity.is_current,
            is_readonly=entity.is_readonly,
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
                raise StudyYearCodeExistsAsSoftDeletedError(
                    code=entity.code,
                    study_year_name=existing.name,
                ) from error
            raise StudyYearCodeAlreadyExistsError(entity.code) from error

    async def update(self, entity: StudyYearEntity) -> None:
        """Persist changes made to an existing study year."""
        row = await self._load(entity.id)
        row.name = entity.name
        row.is_current = entity.is_current
        row.is_readonly = entity.is_readonly
        row.is_active = entity.is_active
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def delete(self, entity: StudyYearEntity) -> None:
        """Soft-delete a study year."""
        row = await self._load(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def restore(self, entity: StudyYearEntity) -> None:
        """Clear the soft-delete marker of a study year."""
        row = await self._load(entity.id)
        row.is_deleted = entity.is_deleted
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def _load(self, study_year_id: uuid.UUID) -> StudyYear:
        row = await self._session.get(StudyYear, study_year_id)
        if row is None:
            raise StudyYearNotFoundError(study_year_id)
        return row


def _to_entity(row: StudyYear) -> StudyYearEntity:
    return StudyYearEntity(
        id=row.id,
        code=row.code,
        name=row.name,
        is_current=row.is_current,
        is_readonly=row.is_readonly,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )
