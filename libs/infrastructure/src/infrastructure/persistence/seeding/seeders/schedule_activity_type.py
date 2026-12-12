"""Seed data for schedule activity types."""

import uuid
from dataclasses import dataclass
from typing import Final

from sqlalchemy import func, literal_column
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.master_data.schedule_activity_type import (
    ScheduleActivityType,
)
from infrastructure.persistence.seeding.base import Seeder, SeedOutcome
from infrastructure.persistence.seeding.constants import (
    INSERTED_FLAG_LABEL,
    INSERTED_FLAG_SQL,
    SEED_ACTOR,
)

CONFLICT_COLUMNS: Final[tuple[str, ...]] = ("code",)


@dataclass(frozen=True, slots=True)
class ScheduleActivityTypeSeed:
    """A single schedule activity type row to seed."""

    id: uuid.UUID
    code: str
    name: str
    color: str
    is_system: bool


SCHEDULE_ACTIVITY_TYPE_SEEDS: Final[tuple[ScheduleActivityTypeSeed, ...]] = (
    ScheduleActivityTypeSeed(
        uuid.UUID("01a260f5-444c-71f8-956f-f20c77558280"),
        "THANHLE",
        "Thánh Lễ",
        "2b7fff",
        True,
    ),
    ScheduleActivityTypeSeed(
        uuid.UUID("01a260f5-444c-71f8-956f-f20d10663dbe"),
        "GIAOLY",
        "Giáo Lý",
        "00c16a",
        True,
    ),
    ScheduleActivityTypeSeed(
        uuid.UUID("01a260f5-444c-71f8-956f-f20eb83631d8"),
        "KHAC",
        "Hoạt động khác",
        "d3d3d3",
        True,
    ),
)


class ScheduleActivityTypeSeeder(Seeder):
    """Upsert the schedule activity types."""

    name = "schedule_activity_types"
    enabled = True

    async def run(self, session: AsyncSession) -> SeedOutcome:
        """Insert missing activity types and refresh existing ones."""
        statement = insert(ScheduleActivityType).values(
            [
                {
                    "id": seed.id,
                    "code": seed.code,
                    "name": seed.name,
                    "color": seed.color,
                    "is_system": seed.is_system,
                    "created_by": SEED_ACTOR,
                    "updated_by": SEED_ACTOR,
                }
                for seed in SCHEDULE_ACTIVITY_TYPE_SEEDS
            ]
        )
        statement = statement.on_conflict_do_update(
            index_elements=CONFLICT_COLUMNS,
            set_={
                "name": statement.excluded.name,
                "color": statement.excluded.color,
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
            updated=len(SCHEDULE_ACTIVITY_TYPE_SEEDS) - inserted,
        )
