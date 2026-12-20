from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from models.booking import Booking
from models.vehicle import Vehicle
from models.user import User


class VehicleRepository:
    @staticmethod
    def get_with_provider(session: Session, vehicle_id: int):
        statement = (
            select(Vehicle, User.full_name)
            .join(User, Vehicle.provider_id == User.id)
            .where(Vehicle.id == vehicle_id)
        )
        return session.execute(statement).first()
    @staticmethod
    def create(session: Session, data: dict) -> Vehicle:
        vehicle = Vehicle(**data)
        session.add(vehicle)
        session.flush()
        return vehicle

    @staticmethod
    def get_by_id(session: Session, vehicle_id: int):
        return session.get(Vehicle, vehicle_id)

    @staticmethod
    def list_for_provider(session: Session, provider_id: int):
        statement = (
            select(Vehicle)
            .where(Vehicle.provider_id == provider_id)
            .order_by(Vehicle.created_at.desc())
        )
        return session.scalars(statement).all()

    @staticmethod
    def search(
        session: Session,
        category=None,
        location=None,
        min_price=None,
        max_price=None,
        available_only=True,
        pickup_date=None,
        return_date=None,
    ):
        statement = (
            select(Vehicle, User.full_name)
            .join(User, Vehicle.provider_id == User.id)
            .where(Vehicle.is_active.is_(True))
        )

        if available_only:
            statement = statement.where(
                Vehicle.is_available.is_(True)
            )

        if (pickup_date is None) != (return_date is None):
            raise ValueError(
                "Both pickup_date and return_date are required for date-based availability."
            )

        if pickup_date is not None:
            if return_date <= pickup_date:
                raise ValueError("Return date must be after pickup date.")

            overlapping_booking = exists(
                select(Booking.id).where(
                    Booking.vehicle_id == Vehicle.id,
                    Booking.status.in_(("provider_confirmed", "active")),
                    Booking.pickup_date < return_date,
                    Booking.return_date > pickup_date,
                )
            )
            statement = statement.where(~overlapping_booking)

        if category and category != "All":
            statement = statement.where(
                Vehicle.category == category
            )

        if location:
            statement = statement.where(
                Vehicle.location.ilike(f"%{location}%")
            )

        if min_price is not None:
            statement = statement.where(
                Vehicle.daily_rate >= min_price
            )

        if max_price is not None:
            statement = statement.where(
                Vehicle.daily_rate <= max_price
            )

        statement = statement.order_by(Vehicle.created_at.desc())

        return session.execute(statement).all()

    @staticmethod
    def update_listing_state(
        session: Session,
        vehicle_id: int,
        provider_id: int,
        is_active: bool
    ):
        vehicle = session.scalar(
            select(Vehicle).where(
                Vehicle.id == vehicle_id,
                Vehicle.provider_id == provider_id
            )
        )

        if vehicle is None:
            return None

        vehicle.is_active = is_active
        session.flush()
        return vehicle
