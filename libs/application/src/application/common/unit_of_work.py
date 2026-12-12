"""Transaction boundary port for write use cases."""

from typing import Protocol


class UnitOfWork(Protocol):
    """Commit or discard the current unit of work."""

    async def commit(self) -> None:
        """Persist pending changes."""
        ...

    async def rollback(self) -> None:
        """Discard pending changes."""
        ...
