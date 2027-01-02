"""add students, parent guardians, and student/guardian contacts

Revision ID: b3c4d5e6f7a8
Revises: f1a2b3c4d5e6
Create Date: 2027-01-02 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "b3c4d5e6f7a8"
down_revision: str | Sequence[str] | None = "f1a2b3c4d5e6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "parent_guardian_relations",
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column("code", sa.String(length=20), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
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
        sa.PrimaryKeyConstraint("id", name=op.f("pk_parent_guardian_relations")),
        sa.UniqueConstraint("code", name=op.f("uq_parent_guardian_relations_code")),
        schema="master_data",
    )

    op.create_table(
        "parents_guardians",
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column("saint_name", sa.String(length=50), nullable=True),
        sa.Column("full_name", sa.String(length=50), nullable=False),
        sa.Column("job", sa.String(length=100), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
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
        sa.PrimaryKeyConstraint("id", name=op.f("pk_parents_guardians")),
        schema="directory",
    )

    op.create_table(
        "students",
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("saint_name", sa.String(length=50), nullable=True),
        sa.Column("first_name", sa.String(length=50), nullable=False),
        sa.Column("middle_name", sa.String(length=50), nullable=True),
        sa.Column("last_name", sa.String(length=50), nullable=False),
        sa.Column(
            "gender",
            postgresql.ENUM(
                "MALE",
                "FEMALE",
                name="gender",
                schema="directory",
                create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("date_of_birth", sa.Date(), nullable=True),
        sa.Column("patron_saint_day", sa.SmallInteger(), nullable=True),
        sa.Column("patron_saint_month", sa.SmallInteger(), nullable=True),
        sa.Column("address1", sa.String(length=255), nullable=True),
        sa.Column("address2", sa.String(length=255), nullable=True),
        sa.Column("parish", sa.String(length=30), nullable=True),
        sa.Column("parish_zone", sa.String(length=30), nullable=True),
        sa.Column("parish_sub_zone", sa.String(length=30), nullable=True),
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
        sa.CheckConstraint(
            "patron_saint_day IS NULL OR patron_saint_day BETWEEN 1 AND 31",
            name=op.f("ck_students_patron_saint_day_range"),
        ),
        sa.CheckConstraint(
            "patron_saint_month IS NULL OR patron_saint_month BETWEEN 1 AND 12",
            name=op.f("ck_students_patron_saint_month_range"),
        ),
        sa.CheckConstraint(
            "(patron_saint_day IS NULL) = (patron_saint_month IS NULL)",
            name=op.f("ck_students_patron_saint_day_month_pair"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_students")),
        sa.UniqueConstraint("code", name=op.f("uq_students_code")),
        schema="directory",
    )

    op.create_table(
        "student_code_counters",
        sa.Column("study_year_id", sa.Uuid(), nullable=False),
        sa.Column(
            "last_sequence",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "last_sequence >= 0",
            name=op.f("ck_student_code_counters_last_sequence_nonnegative"),
        ),
        sa.ForeignKeyConstraint(
            ["study_year_id"],
            ["master_data.study_years.id"],
            name=op.f("fk_student_code_counters_study_year_id_study_years"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("study_year_id", name=op.f("pk_student_code_counters")),
        schema="directory",
    )

    op.create_table(
        "student_parents_guardians",
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("parent_guardian_id", sa.Uuid(), nullable=False),
        sa.Column("relation_id", sa.Uuid(), nullable=False),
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
            ["parent_guardian_id"],
            ["directory.parents_guardians.id"],
            name=op.f(
                "fk_student_parents_guardians_parent_guardian_id_parents_guardians"
            ),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["relation_id"],
            ["master_data.parent_guardian_relations.id"],
            name=op.f(
                "fk_student_parents_guardians_relation_id_parent_guardian_relations"
            ),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["student_id"],
            ["directory.students.id"],
            name=op.f("fk_student_parents_guardians_student_id_students"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_student_parents_guardians")),
        schema="directory",
    )
    op.create_index(
        op.f("ix_directory_student_parents_guardians_parent_guardian_id"),
        "student_parents_guardians",
        ["parent_guardian_id"],
        unique=False,
        schema="directory",
    )
    op.create_index(
        op.f("ix_directory_student_parents_guardians_relation_id"),
        "student_parents_guardians",
        ["relation_id"],
        unique=False,
        schema="directory",
    )
    op.create_index(
        op.f("ix_directory_student_parents_guardians_student_id"),
        "student_parents_guardians",
        ["student_id"],
        unique=False,
        schema="directory",
    )
    op.create_index(
        "uq_student_parents_guardians_active_pair",
        "student_parents_guardians",
        ["student_id", "parent_guardian_id"],
        unique=True,
        schema="directory",
        postgresql_where=sa.text("NOT is_deleted"),
    )

    op.alter_column(
        "contacts",
        "catechist_id",
        existing_type=sa.Uuid(),
        nullable=True,
        schema="directory",
    )
    op.add_column(
        "contacts",
        sa.Column("student_id", sa.Uuid(), nullable=True),
        schema="directory",
    )
    op.add_column(
        "contacts",
        sa.Column("parent_guardian_id", sa.Uuid(), nullable=True),
        schema="directory",
    )
    op.add_column(
        "contacts",
        sa.Column("note", sa.Text(), nullable=True),
        schema="directory",
    )
    op.create_foreign_key(
        op.f("fk_contacts_student_id_students"),
        "contacts",
        "students",
        ["student_id"],
        ["id"],
        source_schema="directory",
        referent_schema="directory",
        ondelete="RESTRICT",
    )
    op.create_foreign_key(
        op.f("fk_contacts_parent_guardian_id_parents_guardians"),
        "contacts",
        "parents_guardians",
        ["parent_guardian_id"],
        ["id"],
        source_schema="directory",
        referent_schema="directory",
        ondelete="RESTRICT",
    )
    op.create_index(
        op.f("ix_directory_contacts_parent_guardian_id"),
        "contacts",
        ["parent_guardian_id"],
        unique=False,
        schema="directory",
    )
    op.create_index(
        op.f("ix_directory_contacts_student_id"),
        "contacts",
        ["student_id"],
        unique=False,
        schema="directory",
    )
    op.create_check_constraint(
        op.f("ck_contacts_single_owner"),
        "contacts",
        "num_nonnulls(catechist_id, student_id, parent_guardian_id) = 1",
        schema="directory",
    )
    op.create_index(
        "uq_contacts_primary_per_student",
        "contacts",
        ["student_id"],
        unique=True,
        schema="directory",
        postgresql_where=sa.text("is_primary AND NOT is_deleted"),
    )
    op.create_index(
        "uq_contacts_primary_per_parent_guardian",
        "contacts",
        ["parent_guardian_id"],
        unique=True,
        schema="directory",
        postgresql_where=sa.text("is_primary AND NOT is_deleted"),
    )


def downgrade() -> None:
    bind = op.get_bind()
    has_non_catechist_contacts = bind.execute(
        sa.text(
            "SELECT EXISTS ("
            "SELECT 1 FROM directory.contacts WHERE catechist_id IS NULL"
            ")"
        )
    ).scalar()
    if has_non_catechist_contacts:
        raise RuntimeError(
            "Cannot downgrade while contacts for students or parent guardians exist."
        )

    op.drop_index(
        "uq_contacts_primary_per_parent_guardian",
        table_name="contacts",
        schema="directory",
    )
    op.drop_index(
        "uq_contacts_primary_per_student",
        table_name="contacts",
        schema="directory",
    )
    op.drop_constraint(
        op.f("ck_contacts_single_owner"),
        "contacts",
        type_="check",
        schema="directory",
    )
    op.drop_index(
        op.f("ix_directory_contacts_student_id"),
        table_name="contacts",
        schema="directory",
    )
    op.drop_index(
        op.f("ix_directory_contacts_parent_guardian_id"),
        table_name="contacts",
        schema="directory",
    )
    op.drop_constraint(
        op.f("fk_contacts_parent_guardian_id_parents_guardians"),
        "contacts",
        type_="foreignkey",
        schema="directory",
    )
    op.drop_constraint(
        op.f("fk_contacts_student_id_students"),
        "contacts",
        type_="foreignkey",
        schema="directory",
    )
    op.drop_column("contacts", "note", schema="directory")
    op.drop_column("contacts", "parent_guardian_id", schema="directory")
    op.drop_column("contacts", "student_id", schema="directory")
    op.alter_column(
        "contacts",
        "catechist_id",
        existing_type=sa.Uuid(),
        nullable=False,
        schema="directory",
    )

    op.drop_index(
        "uq_student_parents_guardians_active_pair",
        table_name="student_parents_guardians",
        schema="directory",
    )
    op.drop_index(
        op.f("ix_directory_student_parents_guardians_student_id"),
        table_name="student_parents_guardians",
        schema="directory",
    )
    op.drop_index(
        op.f("ix_directory_student_parents_guardians_relation_id"),
        table_name="student_parents_guardians",
        schema="directory",
    )
    op.drop_index(
        op.f("ix_directory_student_parents_guardians_parent_guardian_id"),
        table_name="student_parents_guardians",
        schema="directory",
    )
    op.drop_table("student_parents_guardians", schema="directory")
    op.drop_table("student_code_counters", schema="directory")
    op.drop_table("students", schema="directory")
    op.drop_table("parents_guardians", schema="directory")
    op.drop_table("parent_guardian_relations", schema="master_data")
