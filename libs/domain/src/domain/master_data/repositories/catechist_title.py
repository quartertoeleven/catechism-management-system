"""Catechist title repository port."""

from __future__ import annotations

from typing import Protocol

from domain.master_data.catechist_title import CatechistTitle


class CatechistTitleRepository(Protocol):
    """Read catechist titles."""

    async def get_by_code(self, code: str) -> CatechistTitle | None:
        """Return the active non-deleted catechist title with the given code."""
        ...
