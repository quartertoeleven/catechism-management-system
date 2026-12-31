"""Seeding infrastructure for reference data."""

from infrastructure.persistence.seeding.base import Seeder, SeedOutcome
from infrastructure.persistence.seeding.registry import SEEDERS, enabled_seeders
from infrastructure.persistence.seeding.runner import SeedReport, run_seeders
from infrastructure.persistence.seeding.seeders import (
    CatechistSeeder,
    CatechistTitleSeeder,
    ContactTypeSeeder,
    ScheduleActivityTypeSeeder,
)

__all__ = [
    "SEEDERS",
    "CatechistSeeder",
    "CatechistTitleSeeder",
    "ContactTypeSeeder",
    "ScheduleActivityTypeSeeder",
    "SeedOutcome",
    "SeedReport",
    "Seeder",
    "enabled_seeders",
    "run_seeders",
]
