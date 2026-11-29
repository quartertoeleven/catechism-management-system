"""Seed data for catechists."""

import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Final

from domain.directory.enums import Gender
from sqlalchemy import literal_column
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.directory.catechist import Catechist
from infrastructure.persistence.seeding.base import Seeder, SeedOutcome
from infrastructure.persistence.seeding.constants import (
    INSERTED_FLAG_LABEL,
    INSERTED_FLAG_SQL,
    SEED_ACTOR,
)

CONFLICT_COLUMNS: Final[tuple[str, ...]] = ("code",)

SEED_TIMEZONE: Final[timezone] = timezone(timedelta(hours=7))
SEED_TIMESTAMP: Final[datetime] = datetime(
    2026, 11, 29, 17, 8, 16, 450_000, tzinfo=SEED_TIMEZONE
)


@dataclass(frozen=True, slots=True)
class CatechistSeed:
    """A single catechist row to seed."""

    id: uuid.UUID
    code: str
    title_id: uuid.UUID
    saint_name: str | None
    first_name: str
    middle_name: str | None
    last_name: str
    gender: Gender
    created_at: datetime
    updated_at: datetime


CATECHIST_SEEDS: Final[tuple[CatechistSeed, ...]] = (
    CatechistSeed(
        id=uuid.UUID("01a20854-f91f-7e79-8e88-d8a69726531a"),
        code="glv-nqm",
        title_id=uuid.UUID("01a207d7-491a-7063-82fc-0197f0fb928b"),
        saint_name="Phêrô",
        first_name="Minh",
        middle_name="Quang",
        last_name="Nguyễn",
        gender=Gender.MALE,
        created_at=SEED_TIMESTAMP,
        updated_at=SEED_TIMESTAMP,
    ),
)


class CatechistSeeder(Seeder):
    """Upsert the catechists."""

    name = "catechists"
    enabled = True

    async def run(self, session: AsyncSession) -> SeedOutcome:
        """Insert missing catechists and refresh the data of existing ones."""
        statement = insert(Catechist).values(
            [
                {
                    "id": seed.id,
                    "code": seed.code,
                    "title_id": seed.title_id,
                    "saint_name": seed.saint_name,
                    "first_name": seed.first_name,
                    "middle_name": seed.middle_name,
                    "last_name": seed.last_name,
                    "gender": seed.gender,
                    "created_at": seed.created_at,
                    "updated_at": seed.updated_at,
                    "created_by": SEED_ACTOR,
                    "updated_by": SEED_ACTOR,
                }
                for seed in CATECHIST_SEEDS
            ]
        )
        statement = statement.on_conflict_do_update(
            index_elements=CONFLICT_COLUMNS,
            set_={
                "title_id": statement.excluded.title_id,
                "saint_name": statement.excluded.saint_name,
                "first_name": statement.excluded.first_name,
                "middle_name": statement.excluded.middle_name,
                "last_name": statement.excluded.last_name,
                "gender": statement.excluded.gender,
                "updated_by": SEED_ACTOR,
                "updated_at": statement.excluded.updated_at,
            },
        ).returning(
            # PostgreSQL leaves `xmax` at 0 for rows that were inserted.
            literal_column(INSERTED_FLAG_SQL).label(INSERTED_FLAG_LABEL)
        )

        result = await session.execute(statement)
        inserted = sum(result.scalars().all())
        return SeedOutcome(
            inserted=inserted,
            updated=len(CATECHIST_SEEDS) - inserted,
        )
