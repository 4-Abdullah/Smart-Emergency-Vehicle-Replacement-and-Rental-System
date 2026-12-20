from sqlalchemy import select
from sqlalchemy.orm import Session, aliased

from models.booking import Booking
from models.vehicle import Vehicle
from models.user import User


class BookingRepository:

    ACTIVE_STATUSES = (
        "provider_confirmed",
        "active"
    )

    @staticmethod
    def create(
        session: Session,
        booking_data: dict
    ):

        booking = Booking(**booking_data)

        session.add(booking)
        session.flush()

        return booking

    @staticmethod
    def get_by_id(
        session: Session,
        booking_id: int
    ):

        return session.get(
            Booking,
            booking_id
        )

    @staticmethod
    def get_by_id_for_update(
        session: Session,
        booking_id: int
    ):

        statement = (
            select(Booking)
            .where(Booking.id == booking_id)
            .with_for_update()
        )

        return session.scalar(statement)

    @staticmethod
    def lock_vehicle(
        session: Session,
        vehicle_id: int
    ):

        statement = (
            select(Vehicle)
            .where(Vehicle.id == vehicle_id)
            .with_for_update()
        )

        return session.scalar(statement)

    @staticmethod
    def get_vehicle(
        session: Session,
        vehicle_id: int
    ):

        return session.get(
            Vehicle,
            vehicle_id
        )

    @staticmethod
    def get_user(
        session: Session,
        user_id: int
    ):

        return session.get(
            User,
            user_id
        )

    @staticmethod
    def has_confirmed_overlap(
        session: Session,
        vehicle_id: int,
        pickup_date,
        return_date,
        exclude_booking_id=None,
    ) -> bool:

        statement = select(
            Booking.id
        ).where(
            Booking.vehicle_id == vehicle_id,

            Booking.status.in_(
                BookingRepository.ACTIVE_STATUSES
            ),

            Booking.pickup_date < return_date,
            Booking.return_date > pickup_date,
        )

        if exclude_booking_id is not None:

            statement = statement.where(
                Booking.id != exclude_booking_id
            )

        return (
            session.scalar(
                statement.limit(1)
            ) is not None
        )

    @staticmethod
    def customer_bookings(
        session: Session,
        customer_id: int
    ):

        statement = (
            select(
                Booking,
                Vehicle,
                User.full_name
            )

            .join(
                Vehicle,
                Booking.vehicle_id == Vehicle.id
            )

            .join(
                User,
                Booking.provider_id == User.id
            )

            .where(
                Booking.customer_id == customer_id
            )

            .order_by(
                Booking.created_at.desc()
            )
        )

        return session.execute(
            statement
        ).all()

    @staticmethod
    def provider_bookings(
        session: Session,
        provider_id: int
    ):

        statement = (
            select(
                Booking,
                Vehicle,
                User.full_name
            )

            .join(
                Vehicle,
                Booking.vehicle_id == Vehicle.id
            )

            .join(
                User,
                Booking.customer_id == User.id
            )

            .where(
                Booking.provider_id == provider_id
            )

            .order_by(
                Booking.created_at.desc()
            )
        )

        return session.execute(
            statement
        ).all()

    @staticmethod
    def all_bookings(session: Session):
        """
        Return every booking with its customer and provider names.
        """

        customer = aliased(User)
        provider = aliased(User)

        statement = (
            select(
                Booking,
                Vehicle,
                customer.full_name,
                provider.full_name,
            )

            .join(
                Vehicle,
                Booking.vehicle_id == Vehicle.id
            )

            .join(
                customer,
                Booking.customer_id == customer.id
            )

            .join(
                provider,
                Booking.provider_id == provider.id
            )

            .order_by(
                Booking.created_at.desc()
            )
        )

        return session.execute(
            statement
        ).all()

    @staticmethod
    def flush(session: Session):

        session.flush()
