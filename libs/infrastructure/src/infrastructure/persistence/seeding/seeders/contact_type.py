"""Seed data for contact types."""

import uuid
from dataclasses import dataclass
from typing import Final

from sqlalchemy import func, literal_column
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.master_data.contact_type import ContactType
from infrastructure.persistence.seeding.base import Seeder, SeedOutcome
from infrastructure.persistence.seeding.constants import (
    INSERTED_FLAG_LABEL,
    INSERTED_FLAG_SQL,
    SEED_ACTOR,
)

CONFLICT_COLUMNS: Final[tuple[str, ...]] = ("code",)


@dataclass(frozen=True, slots=True)
class ContactTypeSeed:
    """A single contact type row to seed."""

    id: uuid.UUID
    code: str
    name: str
    icon_name: str
    is_system: bool


CONTACT_TYPE_SEEDS: Final[tuple[ContactTypeSeed, ...]] = (
    ContactTypeSeed(
        uuid.UUID("01a2c4a0-0000-7000-8000-000000000001"),
        "PHONE",
        "Điện thoại",
        "i-lucide-phone",
        True,
    ),
    ContactTypeSeed(
        uuid.UUID("01a2c4a0-0000-7000-8000-000000000002"),
        "EMAIL",
        "Email",
        "i-lucide-mail",
        True,
    ),
    ContactTypeSeed(
        uuid.UUID("01a2c4a0-0000-7000-8000-000000000003"),
        "OTHER",
        "Khác",
        "i-lucide-circle-ellipsis",
        True,
    ),
)


class ContactTypeSeeder(Seeder):
    """Upsert the contact types."""

    name = "contact_types"
    enabled = True

    async def run(self, session: AsyncSession) -> SeedOutcome:
        """Insert missing contact types and refresh existing ones."""
        statement = insert(ContactType).values(
            [
                {
                    "id": seed.id,
                    "code": seed.code,
                    "name": seed.name,
                    "icon_name": seed.icon_name,
                    "is_system": seed.is_system,
                    "created_by": SEED_ACTOR,
                    "updated_by": SEED_ACTOR,
                }
                for seed in CONTACT_TYPE_SEEDS
            ]
        )
        statement = statement.on_conflict_do_update(
            index_elements=CONFLICT_COLUMNS,
            set_={
                "name": statement.excluded.name,
                "icon_name": statement.excluded.icon_name,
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
            updated=len(CONTACT_TYPE_SEEDS) - inserted,
        )
