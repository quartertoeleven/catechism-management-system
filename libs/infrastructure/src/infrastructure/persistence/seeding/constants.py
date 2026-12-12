"""Constants for the seeding layer."""

from typing import Final

from domain.constants import SYSTEM_ACTOR_CODE

SEED_ACTOR: Final[str] = SYSTEM_ACTOR_CODE

INSERTED_FLAG_SQL: Final[str] = "xmax = 0"
INSERTED_FLAG_LABEL: Final[str] = "inserted"
