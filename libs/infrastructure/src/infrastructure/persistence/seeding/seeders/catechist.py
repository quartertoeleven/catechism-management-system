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

CONFLICT_COLUMNS: Final[tuple[str, ...]] = ("id",)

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
        code="GLV-NQM",
        title_id=uuid.UUID("01a207d7-491a-7063-82fc-0197f0fb928b"),
        saint_name="Phêrô",
        first_name="Minh",
        middle_name="Quang",
        last_name="Nguyễn",
        gender=Gender.MALE,
        created_at=SEED_TIMESTAMP,
        updated_at=SEED_TIMESTAMP,
    ),
    CatechistSeed(
        id=uuid.UUID("01a2bad3-f498-77ab-9556-aeec5485bd2b"),
        code="GLV-NTL",
        title_id=uuid.UUID("01a207d7-491a-7063-82fc-01986cf648b3"),
        saint_name="Maria",
        first_name="Lan",
        middle_name="Thị",
        last_name="Nguyễn",
        gender=Gender.FEMALE,
        created_at=SEED_TIMESTAMP,
        updated_at=SEED_TIMESTAMP,
    ),
    CatechistSeed(
        id=uuid.UUID("01a2bad3-f498-77ab-9556-aeed6f1a3fac"),
        code="GLV-TVH",
        title_id=uuid.UUID("01a207d7-491a-7063-82fc-0197f0fb928b"),
        saint_name="Giuse",
        first_name="Hùng",
        middle_name="Văn",
        last_name="Trần",
        gender=Gender.MALE,
        created_at=SEED_TIMESTAMP,
        updated_at=SEED_TIMESTAMP,
    ),
    CatechistSeed(
        id=uuid.UUID("01a2bad3-f498-77ab-9556-aeeefb021694"),
        code="GLV-LTA",
        title_id=uuid.UUID("01a207d7-491a-7063-82fc-01986cf648b3"),
        saint_name="Anna",
        first_name="Anh",
        middle_name="Thị",
        last_name="Lê",
        gender=Gender.FEMALE,
        created_at=SEED_TIMESTAMP,
        updated_at=SEED_TIMESTAMP,
    ),
    CatechistSeed(
        id=uuid.UUID("01a2bad3-f498-77ab-9556-aeef10264fc7"),
        code="GLV-PTT",
        title_id=uuid.UUID("01a207d7-491a-7063-82fc-0197f0fb928b"),
        saint_name="Gioan",
        first_name="Tuấn",
        middle_name="Minh",
        last_name="Phạm",
        gender=Gender.MALE,
        created_at=SEED_TIMESTAMP,
        updated_at=SEED_TIMESTAMP,
    ),
    CatechistSeed(
        id=uuid.UUID("01a2bad3-f498-77ab-9556-aef0e4081fa9"),
        code="GLV-HTT",
        title_id=uuid.UUID("01a207d7-491a-7063-82fc-01986cf648b3"),
        saint_name="Têrêsa",
        first_name="Thảo",
        middle_name="Ngọc",
        last_name="Hoàng",
        gender=Gender.FEMALE,
        created_at=SEED_TIMESTAMP,
        updated_at=SEED_TIMESTAMP,
    ),
    CatechistSeed(
        id=uuid.UUID("01a2bad3-f498-77ab-9556-aef12b6e354f"),
        code="GLV-HVD",
        title_id=uuid.UUID("01a207d7-491a-7063-82fc-0197f0fb928b"),
        saint_name="Phaolô",
        first_name="Đức",
        middle_name="Văn",
        last_name="Huỳnh",
        gender=Gender.MALE,
        created_at=SEED_TIMESTAMP,
        updated_at=SEED_TIMESTAMP,
    ),
    CatechistSeed(
        id=uuid.UUID("01a2bad3-f498-77ab-9556-aef26db9e8d7"),
        code="GLV-VTM",
        title_id=uuid.UUID("01a207d7-491a-7063-82fc-01986cf648b3"),
        saint_name="Monica",
        first_name="My",
        middle_name="Thị",
        last_name="Vũ",
        gender=Gender.FEMALE,
        created_at=SEED_TIMESTAMP,
        updated_at=SEED_TIMESTAMP,
    ),
    CatechistSeed(
        id=uuid.UUID("01a2bad3-f498-77ab-9556-aef3aef6fb27"),
        code="GLV-DQK",
        title_id=uuid.UUID("01a207d7-491a-7063-82fc-0197f0fb928b"),
        saint_name="Antôn",
        first_name="Khánh",
        middle_name="Quốc",
        last_name="Đặng",
        gender=Gender.MALE,
        created_at=SEED_TIMESTAMP,
        updated_at=SEED_TIMESTAMP,
    ),
    CatechistSeed(
        id=uuid.UUID("01a2bad3-f498-77ab-9556-aef4c2e1b8d0"),
        code="GLV-BTN",
        title_id=uuid.UUID("01a207d7-491a-7063-82fc-01986cf648b3"),
        saint_name="Catarina",
        first_name="Nga",
        middle_name="Thị",
        last_name="Bùi",
        gender=Gender.FEMALE,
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
                "code": statement.excluded.code,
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
