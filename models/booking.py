
from datetime import date, datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class Booking(Base):
    __tablename__ = "bookings"

    __table_args__ = (
        CheckConstraint(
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
        CheckConstraint(
            "payment_status IN ('unpaid', 'mock_paid', 'refunded')",
            name="ck_bookings_payment_status",
        ),
        CheckConstraint(
            "return_date > pickup_date",
            name="ck_bookings_date_range",
        ),
        CheckConstraint(
            "daily_rate_snapshot > 0",
            name="ck_bookings_daily_rate",
        ),
        CheckConstraint(
            "rental_days > 0",
            name="ck_bookings_rental_days",
        ),
        CheckConstraint(
            "total_price >= 0",
            name="ck_bookings_total_price",
        ),
        Index("ix_bookings_customer_id", "customer_id"),
        Index("ix_bookings_provider_id", "provider_id"),
        Index("ix_bookings_vehicle_id", "vehicle_id"),
        Index("ix_bookings_status", "status"),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    customer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    provider_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    vehicle_id: Mapped[int] = mapped_column(
        ForeignKey("vehicles.id", ondelete="RESTRICT"),
        nullable=False,
    )

    # Emergency breakdown information
    breakdown_description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    breakdown_location: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    requested_category: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # Rental period
    pickup_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    return_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    # Price snapshot: future vehicle price changes won't
    # change the amount agreed for this booking.
    daily_rate_snapshot: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    rental_days: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    total_price: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="pending_provider",
    )

    provider_note: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    payment_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="unpaid",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
