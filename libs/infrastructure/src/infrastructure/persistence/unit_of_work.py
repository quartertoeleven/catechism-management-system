"""SQLAlchemy implementation of the unit of work port."""

from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession


class SqlAlchemyUnitOfWork:
    """Commit or roll back a request-scoped session."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._committed = False

    async def __aenter__(self) -> Self:
        """Enter the unit of work scope."""
        self._committed = False
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Roll back when the scope fails before a successful commit."""
        if exc_type is not None and not self._committed:
            await self._session.rollback()

    async def commit(self) -> None:
        """Persist pending changes."""
        await self._session.commit()
        self._committed = True

    async def rollback(self) -> None:
        """Discard pending changes."""
        await self._session.rollback()
        self._committed = False
