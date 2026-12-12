"""SQLAlchemy implementation of the unit of work port."""

from sqlalchemy.ext.asyncio import AsyncSession


class SqlAlchemyUnitOfWork:
    """Commit or roll back a request-scoped session."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def commit(self) -> None:
        """Persist pending changes."""
        await self._session.commit()

    async def rollback(self) -> None:
        """Discard pending changes."""
        await self._session.rollback()
