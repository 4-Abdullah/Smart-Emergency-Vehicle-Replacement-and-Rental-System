"""Create vehicle listings table.

Revision ID: 0003_vehicles
Revises: 0002_users
"""

from alembic import op
import sqlalchemy as sa


revision = "0003_vehicles"
down_revision = "0002_users"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "vehicles",

        sa.Column("id", sa.Integer(), primary_key=True),

        sa.Column(
            "provider_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False
        ),

        sa.Column("category", sa.String(20), nullable=False),
        sa.Column("make", sa.String(80), nullable=False),
        sa.Column("model", sa.String(80), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),

        sa.Column("location", sa.String(150), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),

        sa.Column("daily_rate", sa.Numeric(10, 2), nullable=False),

        sa.Column("image_url", sa.String(500), nullable=True),
        sa.Column("transmission", sa.String(30), nullable=True),
        sa.Column("fuel_type", sa.String(30), nullable=True),
        sa.Column("seats", sa.Integer(), nullable=True),

        sa.Column(
            "is_available",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true()
        ),

        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true()
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now()
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now()
        ),

        sa.CheckConstraint(
            "category IN ('car', 'motorcycle', 'scooter')",
            name="ck_vehicles_category"
        ),

        sa.CheckConstraint(
            "daily_rate > 0",
            name="ck_vehicles_daily_rate"
        ),

        sa.CheckConstraint(
            "year >= 1950 AND year <= 2100",
            name="ck_vehicles_year"
        ),
    )

    op.create_index(
        "ix_vehicles_provider_id",
        "vehicles",
        ["provider_id"]
    )


def downgrade():
    op.drop_index(
        "ix_vehicles_provider_id",
        table_name="vehicles"
    )

    op.drop_table("vehicles")