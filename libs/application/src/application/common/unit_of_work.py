"""Transaction boundary port for write use cases."""

from types import TracebackType
from typing import Protocol, Self


class UnitOfWork(Protocol):
    """Commit or discard the current unit of work."""

    async def __aenter__(self) -> Self:
        """Enter the unit of work scope."""
        ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Leave the unit of work scope, rolling back on failure."""
        ...

    async def commit(self) -> None:
        """Persist pending changes."""
        ...

    async def rollback(self) -> None:
        """Discard pending changes."""
        ...
