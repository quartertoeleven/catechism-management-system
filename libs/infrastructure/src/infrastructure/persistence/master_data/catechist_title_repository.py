"""SQLAlchemy implementation of the catechist title repository."""

from __future__ import annotations

from domain.master_data.catechist_title import CatechistTitle as CatechistTitleEntity
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.master_data.catechist_title import CatechistTitle


class SqlAlchemyCatechistTitleRepository:
    """Read catechist titles from PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_code(self, code: str) -> CatechistTitleEntity | None:
        """Return the active non-deleted catechist title with the given code."""
        row = await self._session.scalar(
            select(CatechistTitle).where(
                CatechistTitle.code == code,
                CatechistTitle.is_deleted.is_(False),
                CatechistTitle.is_active.is_(True),
            )
        )
        if row is None:
            return None
        return CatechistTitleEntity(
            id=row.id,
            code=row.code,
            name=row.name,
            is_active=row.is_active,
            is_deleted=row.is_deleted,
            created_at=row.created_at,
            updated_at=row.updated_at,
            created_by=row.created_by,
            updated_by=row.updated_by,
        )
