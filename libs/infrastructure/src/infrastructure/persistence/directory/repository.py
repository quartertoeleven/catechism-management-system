"""SQLAlchemy implementation of the catechist repository."""

from __future__ import annotations

import uuid
from collections.abc import Collection

from domain.directory.catechist import Catechist as CatechistEntity
from domain.directory.enums import Gender
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from infrastructure.persistence.directory.catechist import Catechist


class SqlAlchemyCatechistRepository:
    """Read catechists from PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, catechist_id: uuid.UUID) -> CatechistEntity | None:
        """Return the catechist with the given id, if any."""
        row = await self._session.scalar(
            select(Catechist)
            .options(selectinload(Catechist.title))
            .where(Catechist.id == catechist_id)
        )
        if row is None or row.is_deleted:
            return None
        return _to_entity(row)

    async def get_many_by_ids(
        self,
        catechist_ids: Collection[uuid.UUID],
    ) -> list[CatechistEntity]:
        """Return catechists matching the given ids."""
        if not catechist_ids:
            return []

        rows = await self._session.scalars(
            select(Catechist)
            .options(selectinload(Catechist.title))
            .where(
                Catechist.id.in_(catechist_ids),
                Catechist.is_deleted.is_(False),
            )
        )
        return [_to_entity(row) for row in rows]

    async def get_many_by_codes(
        self,
        codes: Collection[str],
    ) -> list[CatechistEntity]:
        """Return catechists matching the given codes."""
        if not codes:
            return []

        rows = await self._session.scalars(
            select(Catechist)
            .options(selectinload(Catechist.title))
            .where(
                Catechist.code.in_(codes),
                Catechist.is_deleted.is_(False),
            )
        )
        return [_to_entity(row) for row in rows]

    async def list(
        self,
        *,
        include_inactive: bool = False,
        query: str | None = None,
        ids: Collection[uuid.UUID] | None = None,
    ) -> list[CatechistEntity]:
        """Return filtered catechists ordered by last, middle and first name."""
        statement = (
            select(Catechist)
            .options(selectinload(Catechist.title))
            .where(Catechist.is_deleted.is_(False))
        )
        if not include_inactive:
            statement = statement.where(Catechist.is_active.is_(True))
        if ids is not None:
            if not ids:
                return []
            statement = statement.where(Catechist.id.in_(ids))
        if query is not None:
            term = query.strip()
            if term:
                pattern = f"%{_escape_like(term)}%"
                full_name = func.concat_ws(
                    " ",
                    Catechist.last_name,
                    Catechist.middle_name,
                    Catechist.first_name,
                )
                statement = statement.where(
                    or_(
                        Catechist.code.ilike(pattern, escape="\\"),
                        full_name.ilike(pattern, escape="\\"),
                    )
                )
        statement = statement.order_by(
            Catechist.last_name,
            Catechist.middle_name,
            Catechist.first_name,
            Catechist.code,
        )
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _to_entity(row: Catechist) -> CatechistEntity:
    return CatechistEntity(
        id=row.id,
        code=row.code,
        saint_name=row.saint_name,
        first_name=row.first_name,
        middle_name=row.middle_name,
        last_name=row.last_name,
        gender=Gender(row.gender),
        title_id=row.title_id,
        title_name=row.title.name,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )
