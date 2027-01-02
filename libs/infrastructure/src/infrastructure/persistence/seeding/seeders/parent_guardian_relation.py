"""Seed data for parent guardian relations."""

import uuid
from dataclasses import dataclass
from typing import Final

from sqlalchemy import func, literal_column
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.master_data.parent_guardian_relation import (
    ParentGuardianRelation,
)
from infrastructure.persistence.seeding.base import Seeder, SeedOutcome
from infrastructure.persistence.seeding.constants import (
    INSERTED_FLAG_LABEL,
    INSERTED_FLAG_SQL,
    SEED_ACTOR,
)

CONFLICT_COLUMNS: Final[tuple[str, ...]] = ("code",)


@dataclass(frozen=True, slots=True)
class ParentGuardianRelationSeed:
    """A single parent guardian relation row to seed."""

    id: uuid.UUID
    code: str
    name: str
    is_system: bool


PARENT_GUARDIAN_RELATION_SEEDS: Final[tuple[ParentGuardianRelationSeed, ...]] = (
    ParentGuardianRelationSeed(
        uuid.UUID("01a2c4a0-0000-7000-8000-000000000101"),
        "CHA",
        "Cha",
        True,
    ),
    ParentGuardianRelationSeed(
        uuid.UUID("01a2c4a0-0000-7000-8000-000000000102"),
        "ME",
        "Mẹ",
        True,
    ),
    ParentGuardianRelationSeed(
        uuid.UUID("01a2c4a0-0000-7000-8000-000000000103"),
        "ANH",
        "Anh",
        True,
    ),
    ParentGuardianRelationSeed(
        uuid.UUID("01a2c4a0-0000-7000-8000-000000000104"),
        "CHI",
        "Chị",
        True,
    ),
    ParentGuardianRelationSeed(
        uuid.UUID("01a2c4a0-0000-7000-8000-000000000105"),
        "ONG",
        "Ông",
        True,
    ),
    ParentGuardianRelationSeed(
        uuid.UUID("01a2c4a0-0000-7000-8000-000000000106"),
        "BA",
        "Bà",
        True,
    ),
    ParentGuardianRelationSeed(
        uuid.UUID("01a2c4a0-0000-7000-8000-000000000107"),
        "KHAC",
        "Khác",
        True,
    ),
)


class ParentGuardianRelationSeeder(Seeder):
    """Upsert the parent guardian relations."""

    name = "parent_guardian_relations"
    enabled = True

    async def run(self, session: AsyncSession) -> SeedOutcome:
        """Insert missing relations and refresh existing ones."""
        statement = insert(ParentGuardianRelation).values(
            [
                {
                    "id": seed.id,
                    "code": seed.code,
                    "name": seed.name,
                    "is_system": seed.is_system,
                    "created_by": SEED_ACTOR,
                    "updated_by": SEED_ACTOR,
                }
                for seed in PARENT_GUARDIAN_RELATION_SEEDS
            ]
        )
        statement = statement.on_conflict_do_update(
            index_elements=CONFLICT_COLUMNS,
            set_={
                "name": statement.excluded.name,
                "is_system": statement.excluded.is_system,
                "updated_by": SEED_ACTOR,
                "updated_at": func.now(),
            },
        ).returning(
            # PostgreSQL leaves `xmax` at 0 for rows that were inserted.
            literal_column(INSERTED_FLAG_SQL).label(INSERTED_FLAG_LABEL)
        )

        result = await session.execute(statement)
        inserted = sum(result.scalars().all())
        return SeedOutcome(
            inserted=inserted,
            updated=len(PARENT_GUARDIAN_RELATION_SEEDS) - inserted,
        )
