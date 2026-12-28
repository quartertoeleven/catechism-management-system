"""add grades

Revision ID: c4f1a2b3d4e5
Revises: 9ae71b89dbba
Create Date: 2026-12-16 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c4f1a2b3d4e5"
down_revision: str | Sequence[str] | None = "9ae71b89dbba"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "grades",
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column("code", sa.String(length=20), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("leader_catechist_id", sa.Uuid(), nullable=False),
        sa.Column("vice_leader_catechist_id", sa.Uuid(), nullable=False),
        sa.Column("secretary_catechist_id", sa.Uuid(), nullable=True),
        sa.Column("treasurer_catechist_id", sa.Uuid(), nullable=True),
        sa.Column("study_year_id", sa.Uuid(), nullable=False),
        sa.Column(
            "is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False
        ),
        sa.Column(
            "is_deleted", sa.Boolean(), server_default=sa.text("false"), nullable=False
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
            ["leader_catechist_id"],
            ["directory.catechists.id"],
            name=op.f("fk_grades_leader_catechist_id_catechists"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["vice_leader_catechist_id"],
            ["directory.catechists.id"],
            name=op.f("fk_grades_vice_leader_catechist_id_catechists"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["secretary_catechist_id"],
            ["directory.catechists.id"],
            name=op.f("fk_grades_secretary_catechist_id_catechists"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["treasurer_catechist_id"],
            ["directory.catechists.id"],
            name=op.f("fk_grades_treasurer_catechist_id_catechists"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["study_year_id"],
            ["master_data.study_years.id"],
            name=op.f("fk_grades_study_year_id_study_years"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_grades")),
        schema="study_year",
    )
    op.create_index(
        op.f("ix_study_year_grades_code"),
        "grades",
        ["code"],
        unique=True,
        schema="study_year",
    )
    op.create_index(
        op.f("ix_study_year_grades_study_year_id"),
        "grades",
        ["study_year_id"],
        unique=False,
        schema="study_year",
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_study_year_grades_study_year_id"),
        table_name="grades",
        schema="study_year",
    )
    op.drop_index(
        op.f("ix_study_year_grades_code"),
        table_name="grades",
        schema="study_year",
    )
    op.drop_table("grades", schema="study_year")
