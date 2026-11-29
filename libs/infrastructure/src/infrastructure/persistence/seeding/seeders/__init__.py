"""Concrete seeders."""

from infrastructure.persistence.seeding.seeders.catechist import CatechistSeeder
from infrastructure.persistence.seeding.seeders.catechist_title import (
    CatechistTitleSeeder,
)

__all__ = ["CatechistSeeder", "CatechistTitleSeeder"]
