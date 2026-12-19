from sqlalchemy import select
from sqlalchemy.orm import Session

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
        available_only=True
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