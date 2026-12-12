"""add is active and is deleted to catechists and catechist titles

Revision ID: b7c2a9d4e11f
Revises: 8aa68eb100b3
Create Date: 2026-12-12 16:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b7c2a9d4e11f"
down_revision: str | Sequence[str] | None = "8aa68eb100b3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "catechists",
        sa.Column(
            "is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False
        ),
        schema="directory",
    )
    op.add_column(
        "catechists",
        sa.Column(
            "is_deleted", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
        schema="directory",
    )
    op.add_column(
        "catechist_titles",
        sa.Column(
            "is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False
        ),
        schema="master_data",
    )
    op.add_column(
        "catechist_titles",
        sa.Column(
            "is_deleted", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
        schema="master_data",
    )


def downgrade() -> None:
    op.drop_column("catechist_titles", "is_deleted", schema="master_data")
    op.drop_column("catechist_titles", "is_active", schema="master_data")
    op.drop_column("catechists", "is_deleted", schema="directory")
    op.drop_column("catechists", "is_active", schema="directory")
