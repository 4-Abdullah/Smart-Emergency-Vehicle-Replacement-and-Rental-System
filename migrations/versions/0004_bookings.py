
"""Create emergency vehicle bookings table.

Revision ID: 0004_bookings
Revises: 0003_vehicles
"""

from alembic import op
import sqlalchemy as sa


revision = "0004_bookings"
down_revision = "0003_vehicles"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "bookings",

        sa.Column("id", sa.Integer(), primary_key=True),

        sa.Column(
            "customer_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),

        sa.Column(
            "provider_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),

        sa.Column(
            "vehicle_id",
            sa.Integer(),
            sa.ForeignKey("vehicles.id", ondelete="RESTRICT"),
            nullable=False,
        ),

        sa.Column(
            "breakdown_description",
            sa.Text(),
            nullable=False,
        ),

        sa.Column(
            "breakdown_location",
            sa.String(200),
            nullable=False,
        ),

        sa.Column(
            "requested_category",
            sa.String(20),
            nullable=False,
        ),

        sa.Column("pickup_date", sa.Date(), nullable=False),
        sa.Column("return_date", sa.Date(), nullable=False),

        sa.Column(
            "daily_rate_snapshot",
            sa.Numeric(10, 2),
            nullable=False,
        ),

        sa.Column("rental_days", sa.Integer(), nullable=False),

        sa.Column(
            "total_price",
            sa.Numeric(12, 2),
            nullable=False,
        ),

        sa.Column(
            "status",
            sa.String(30),
            nullable=False,
            server_default="pending_provider",
        ),

        sa.Column("provider_note", sa.Text(), nullable=True),

        sa.Column(
            "payment_status",
            sa.String(20),
            nullable=False,
            server_default="unpaid",
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),

        sa.CheckConstraint(
            "status IN ("
            "'pending_provider', "
            "'provider_confirmed', "
            "'rejected', "
            "'active', "
            "'completed', "
            "'cancelled'"
            ")",
            name="ck_bookings_status",
        ),

        sa.CheckConstraint(
            "payment_status IN ('unpaid', 'mock_paid', 'refunded')",
            name="ck_bookings_payment_status",
        ),

        sa.CheckConstraint(
            "return_date > pickup_date",
            name="ck_bookings_date_range",
        ),

        sa.CheckConstraint(
            "daily_rate_snapshot > 0",
            name="ck_bookings_daily_rate",
        ),

        sa.CheckConstraint(
            "rental_days > 0",
            name="ck_bookings_rental_days",
        ),

        sa.CheckConstraint(
            "total_price >= 0",
            name="ck_bookings_total_price",
        ),
    )

    op.create_index(
        "ix_bookings_customer_id",
        "bookings",
        ["customer_id"],
    )

    op.create_index(
        "ix_bookings_provider_id",
        "bookings",
        ["provider_id"],
    )

    op.create_index(
        "ix_bookings_vehicle_id",
        "bookings",
        ["vehicle_id"],
    )

    op.create_index(
        "ix_bookings_status",
        "bookings",
        ["status"],
    )


def downgrade():
    op.drop_index("ix_bookings_status", table_name="bookings")
    op.drop_index("ix_bookings_vehicle_id", table_name="bookings")
    op.drop_index("ix_bookings_provider_id", table_name="bookings")
    op.drop_index("ix_bookings_customer_id", table_name="bookings")

    op.drop_table("bookings")
