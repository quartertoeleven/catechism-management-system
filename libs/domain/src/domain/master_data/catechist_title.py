"""Catechist title domain entity."""

from __future__ import annotations

from dataclasses import dataclass

from domain.base_entity import BaseEntity


@dataclass(frozen=True, slots=True, kw_only=True)
class CatechistTitle(BaseEntity):
    """Classification assigned to a catechist."""

    code: str
    name: str
