"""add catechist profile fields, contact types and contacts

Revision ID: f1a2b3c4d5e6
Revises: e3f4a5b6c7d8
Create Date: 2026-12-31 13:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f1a2b3c4d5e6"
down_revision: str | Sequence[str] | None = "e3f4a5b6c7d8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "contact_types",
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column("code", sa.String(length=20), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("icon_name", sa.String(length=100), nullable=True),
        sa.Column(
            "is_system", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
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
        sa.PrimaryKeyConstraint("id", name=op.f("pk_contact_types")),
        sa.UniqueConstraint("code", name=op.f("uq_contact_types_code")),
        schema="master_data",
    )

    op.add_column(
        "catechists",
        sa.Column("date_of_birth", sa.Date(), nullable=True),
        schema="directory",
    )
    op.add_column(
        "catechists",
        sa.Column("patron_saint_day", sa.SmallInteger(), nullable=True),
        schema="directory",
    )
    op.add_column(
        "catechists",
        sa.Column("patron_saint_month", sa.SmallInteger(), nullable=True),
        schema="directory",
    )
    op.add_column(
        "catechists",
        sa.Column("address1", sa.String(length=255), nullable=True),
        schema="directory",
    )
    op.add_column(
        "catechists",
        sa.Column("address2", sa.String(length=255), nullable=True),
        schema="directory",
    )
    op.add_column(
        "catechists",
        sa.Column("baptism_date", sa.Date(), nullable=True),
        schema="directory",
    )
    op.add_column(
        "catechists",
        sa.Column("confirmation_date", sa.Date(), nullable=True),
        schema="directory",
    )
    op.add_column(
        "catechists",
        sa.Column("catechism_graduation_date", sa.Date(), nullable=True),
        schema="directory",
    )
    op.add_column(
        "catechists",
        sa.Column("catechist_promise_date", sa.Date(), nullable=True),
        schema="directory",
    )
    op.add_column(
        "catechists",
        sa.Column("avatar_data", sa.LargeBinary(), nullable=True),
        schema="directory",
    )
    op.create_check_constraint(
        op.f("ck_catechists_patron_saint_day_range"),
        "catechists",
        "patron_saint_day IS NULL OR patron_saint_day BETWEEN 1 AND 31",
        schema="directory",
    )
    op.create_check_constraint(
        op.f("ck_catechists_patron_saint_month_range"),
        "catechists",
        "patron_saint_month IS NULL OR patron_saint_month BETWEEN 1 AND 12",
        schema="directory",
    )
    op.create_check_constraint(
        op.f("ck_catechists_patron_saint_day_month_pair"),
        "catechists",
        "(patron_saint_day IS NULL) = (patron_saint_month IS NULL)",
        schema="directory",
    )

    op.create_table(
        "contacts",
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column("catechist_id", sa.Uuid(), nullable=False),
        sa.Column("contact_type_id", sa.Uuid(), nullable=False),
        sa.Column("value", sa.String(length=255), nullable=False),
        sa.Column(
            "is_primary", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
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
            ["catechist_id"],
            ["directory.catechists.id"],
            name=op.f("fk_contacts_catechist_id_catechists"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["contact_type_id"],
            ["master_data.contact_types.id"],
            name=op.f("fk_contacts_contact_type_id_contact_types"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_contacts")),
        schema="directory",
    )
    op.create_index(
        op.f("ix_directory_contacts_catechist_id"),
        "contacts",
        ["catechist_id"],
        unique=False,
        schema="directory",
    )
    op.create_index(
        op.f("ix_directory_contacts_contact_type_id"),
        "contacts",
        ["contact_type_id"],
        unique=False,
        schema="directory",
    )
    op.create_index(
        "uq_contacts_primary_per_catechist",
        "contacts",
        ["catechist_id"],
        unique=True,
        schema="directory",
        postgresql_where=sa.text("is_primary AND NOT is_deleted"),
    )


def downgrade() -> None:
    op.drop_index(
        "uq_contacts_primary_per_catechist",
        table_name="contacts",
        schema="directory",
    )
    op.drop_index(
        op.f("ix_directory_contacts_contact_type_id"),
        table_name="contacts",
        schema="directory",
    )
    op.drop_index(
        op.f("ix_directory_contacts_catechist_id"),
        table_name="contacts",
        schema="directory",
    )
    op.drop_table("contacts", schema="directory")

    op.drop_constraint(
        op.f("ck_catechists_patron_saint_day_month_pair"),
        "catechists",
        type_="check",
        schema="directory",
    )
    op.drop_constraint(
        op.f("ck_catechists_patron_saint_month_range"),
        "catechists",
        type_="check",
        schema="directory",
    )
    op.drop_constraint(
        op.f("ck_catechists_patron_saint_day_range"),
        "catechists",
        type_="check",
        schema="directory",
    )
    op.drop_column("catechists", "avatar_data", schema="directory")
    op.drop_column("catechists", "catechist_promise_date", schema="directory")
    op.drop_column("catechists", "catechism_graduation_date", schema="directory")
    op.drop_column("catechists", "confirmation_date", schema="directory")
    op.drop_column("catechists", "baptism_date", schema="directory")
    op.drop_column("catechists", "address2", schema="directory")
    op.drop_column("catechists", "address1", schema="directory")
    op.drop_column("catechists", "patron_saint_month", schema="directory")
    op.drop_column("catechists", "patron_saint_day", schema="directory")
    op.drop_column("catechists", "date_of_birth", schema="directory")

    op.drop_table("contact_types", schema="master_data")
