"""add units

Revision ID: d5e6f7a8b9c0
Revises: b9b35218023e
Create Date: 2026-12-28 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d5e6f7a8b9c0"
down_revision: str | Sequence[str] | None = "b9b35218023e"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "units",
        sa.Column(
            "id",
            sa.Uuid(),
            server_default=sa.text("uuidv7()"),
            nullable=False,
        ),
        sa.Column("grade_id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("study_year_id", sa.Uuid(), nullable=False),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "is_deleted",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("created_by", sa.Text(), nullable=True),
        sa.Column("updated_by", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["grade_id"],
            ["study_year.grades.id"],
            name=op.f("fk_units_grade_id_grades"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["study_year_id"],
            ["master_data.study_years.id"],
            name=op.f("fk_units_study_year_id_study_years"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_units")),
        schema="study_year",
    )
    op.create_index(
        op.f("ix_study_year_units_code"),
        "units",
        ["code"],
        unique=True,
        schema="study_year",
    )
    op.create_index(
        op.f("ix_study_year_units_grade_id"),
        "units",
        ["grade_id"],
        unique=False,
        schema="study_year",
    )
    op.create_index(
        op.f("ix_study_year_units_study_year_id"),
        "units",
        ["study_year_id"],
        unique=False,
        schema="study_year",
    )
    op.create_table(
        "unit_catechists",
        sa.Column("unit_id", sa.Uuid(), nullable=False),
        sa.Column("catechist_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["catechist_id"],
            ["directory.catechists.id"],
            name=op.f("fk_unit_catechists_catechist_id_catechists"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["unit_id"],
            ["study_year.units.id"],
            name=op.f("fk_unit_catechists_unit_id_units"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "unit_id",
            "catechist_id",
            name=op.f("pk_unit_catechists"),
        ),
        schema="study_year",
    )


def downgrade() -> None:
    op.drop_table("unit_catechists", schema="study_year")
    op.drop_index(
        op.f("ix_study_year_units_study_year_id"),
        table_name="units",
        schema="study_year",
    )
    op.drop_index(
        op.f("ix_study_year_units_grade_id"),
        table_name="units",
        schema="study_year",
    )
    op.drop_index(
        op.f("ix_study_year_units_code"),
        table_name="units",
        schema="study_year",
    )
    op.drop_table("units", schema="study_year")
