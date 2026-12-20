from datetime import date
from decimal import Decimal

from db.session import session_scope
from models.booking import Booking
from models.vehicle import Vehicle
from repositories.booking_repository import BookingRepository


VALID_CATEGORIES = {
    "car",
    "motorcycle",
    "scooter"
}


class BookingService:

    @staticmethod
    def _serialize(booking, vehicle, other_name=None):

        return {
            "id": booking.id,
            "customer_id": booking.customer_id,
            "provider_id": booking.provider_id,
            "vehicle_id": booking.vehicle_id,

            "vehicle_name": (
                f"{vehicle.year} {vehicle.make} {vehicle.model}"
            ),

            "vehicle_category": vehicle.category,
            "vehicle_location": vehicle.location,

            "breakdown_description": booking.breakdown_description,
            "breakdown_location": booking.breakdown_location,
            "requested_category": booking.requested_category,

            "pickup_date": booking.pickup_date,
            "return_date": booking.return_date,

            "daily_rate": float(booking.daily_rate_snapshot),
            "rental_days": booking.rental_days,
            "total_price": float(booking.total_price),

            "status": booking.status,
            "provider_note": booking.provider_note,
            "payment_status": booking.payment_status,

            "other_name": other_name,
            "created_at": booking.created_at,
        }

    @staticmethod
    def _require_role(user, *roles):

        if user is None:
            raise PermissionError(
                "Please sign in first."
            )

        if user.role not in roles:
            raise PermissionError(
                "You do not have permission."
            )

        if not user.is_active:
            raise PermissionError(
                "Your account is inactive."
            )

    @staticmethod
    def create_request(customer, data):

        BookingService._require_role(
            customer,
            "customer"
        )

        description = (
            data.get("breakdown_description") or ""
        ).strip()

        location = (
            data.get("breakdown_location") or ""
        ).strip()

        category = (
            data.get("requested_category") or ""
        ).strip().lower()

        if len(description) < 10:
            raise ValueError(
                "Describe the breakdown in at least 10 characters."
            )

        if not location:
            raise ValueError(
                "Breakdown location is required."
            )

        if category not in VALID_CATEGORIES:
            raise ValueError(
                "Invalid vehicle category."
            )

        pickup_date = data.get("pickup_date")
        return_date = data.get("return_date")

        if not isinstance(pickup_date, date):
            raise ValueError(
                "Invalid pickup date."
            )

        if (
            not isinstance(return_date, date)
            or return_date <= pickup_date
        ):
            raise ValueError(
                "Return date must be after pickup date."
            )

        if pickup_date < date.today():
            raise ValueError(
                "Pickup date cannot be in the past."
            )

        try:
            vehicle_id = int(data.get("vehicle_id"))

        except (TypeError, ValueError):
            raise ValueError(
                "Please select a valid vehicle."
            )

        with session_scope() as session:

            vehicle = session.get(
                Vehicle,
                vehicle_id
            )

            if (
                vehicle is None
                or not vehicle.is_active
                or not vehicle.is_available
            ):
                raise ValueError(
                    "Vehicle is unavailable."
                )

            if vehicle.category != category:
                raise ValueError(
                    "Vehicle category does not match."
                )

            rental_days = (
                return_date - pickup_date
            ).days

            daily_rate = Decimal(
                str(vehicle.daily_rate)
            )

            total_price = (
                daily_rate * rental_days
            )

            booking = BookingRepository.create(
                session,
                {
                    "customer_id": customer.id,
                    "provider_id": vehicle.provider_id,
                    "vehicle_id": vehicle.id,

                    "breakdown_description": description,
                    "breakdown_location": location,
                    "requested_category": category,

                    "pickup_date": pickup_date,
                    "return_date": return_date,

                    "daily_rate_snapshot": daily_rate,
                    "rental_days": rental_days,
                    "total_price": total_price,

                    "status": "pending_provider",
                    "payment_status": "unpaid",
                },
            )

            return BookingService._serialize(
                booking,
                vehicle
            )

    @staticmethod
    def customer_bookings(customer):

        BookingService._require_role(
            customer,
            "customer"
        )

        with session_scope() as session:

            rows = BookingRepository.customer_bookings(
                session,
                customer.id
            )

            return [
                BookingService._serialize(
                    booking,
                    vehicle,
                    provider_name
                )
                for booking, vehicle, provider_name in rows
            ]

    @staticmethod
    def provider_bookings(provider):

        BookingService._require_role(
            provider,
            "provider"
        )

        with session_scope() as session:

            rows = BookingRepository.provider_bookings(
                session,
                provider.id
            )

            return [
                BookingService._serialize(
                    booking,
                    vehicle,
                    customer_name
                )
                for booking, vehicle, customer_name in rows
            ]

    @staticmethod
    def admin_bookings(admin):
        """
        Return all bookings for the read-only administrator overview.
        """

        BookingService._require_role(
            admin,
            "admin"
        )

        with session_scope() as session:

            rows = BookingRepository.all_bookings(
                session
            )

            bookings = []

            for (
                booking,
                vehicle,
                customer_name,
                provider_name
            ) in rows:

                item = BookingService._serialize(
                    booking,
                    vehicle
                )

                item["customer_name"] = customer_name
                item["provider_name"] = provider_name

                bookings.append(item)

            return bookings

    @staticmethod
    def provider_decision(
        user,
        booking_id,
        decision,
        provider_note=None
    ):

        BookingService._require_role(
            user,
            "provider",
            "admin"
        )

        if decision not in {"accept", "reject"}:
            raise ValueError(
                "Invalid booking decision."
            )

        note = (
            (provider_note or "").strip() or None
        )

        if note and len(note) > 1000:
            raise ValueError(
                "Provider note cannot exceed 1000 characters."
            )

        with session_scope() as session:

            booking = BookingRepository.get_by_id_for_update(
                session,
                int(booking_id)
            )

            if booking is None:
                raise ValueError(
                    "Booking not found."
                )

            if (
                user.role == "provider"
                and booking.provider_id != user.id
            ):
                raise PermissionError(
                    "You cannot manage another provider's booking."
                )

            if booking.status != "pending_provider":
                raise ValueError(
                    "Booking has already been processed."
                )

            vehicle = BookingRepository.lock_vehicle(
                session,
                booking.vehicle_id
            )

            if vehicle is None:
                raise ValueError(
                    "Vehicle not found."
                )

            if decision == "accept":

                if (
                    not vehicle.is_active
                    or not vehicle.is_available
                ):
                    raise ValueError(
                        "Vehicle is no longer available."
                    )

                if vehicle.provider_id != booking.provider_id:
                    raise ValueError(
                        "Booking provider does not match vehicle owner."
                    )

                if BookingRepository.has_confirmed_overlap(
                    session,
                    booking.vehicle_id,
                    booking.pickup_date,
                    booking.return_date,
                    exclude_booking_id=booking.id,
                ):
                    raise ValueError(
                        "Another confirmed rental overlaps these dates."
                    )

                booking.status = "provider_confirmed"

            else:

                booking.status = "rejected"

            booking.provider_note = note

            BookingRepository.flush(session)

            customer = BookingRepository.get_user(
                session,
                booking.customer_id
            )

            return BookingService._serialize(
                booking,
                vehicle,
                customer.full_name if customer else None,
            )

    @staticmethod
    def cancel_customer_booking(
        customer,
        booking_id
    ):

        BookingService._require_role(
            customer,
            "customer"
        )

        with session_scope() as session:

            booking = BookingRepository.get_by_id(
                session,
                int(booking_id)
            )

            if booking is None:
                raise ValueError(
                    "Booking not found."
                )

            if booking.customer_id != customer.id:
                raise PermissionError(
                    "You cannot cancel another customer's booking."
                )

            if booking.status not in {
                "pending_provider",
                "provider_confirmed"
            }:
                raise ValueError(
                    "This booking can no longer be cancelled."
                )

            booking.status = "cancelled"

            session.flush()

            return {
                "id": booking.id,
                "status": booking.status
            }

    @staticmethod
    def update_rental_status(
        provider,
        booking_id,
        new_status
    ):

        BookingService._require_role(
            provider,
            "provider",
            "admin"
        )

        if new_status not in {"active", "completed"}:
            raise ValueError(
                "Invalid rental status transition."
            )

        with session_scope() as session:

            booking = BookingRepository.get_by_id(
                session,
                int(booking_id)
            )

            if booking is None:
                raise ValueError(
                    "Booking not found."
                )

            if (
                provider.role != "admin"
                and booking.provider_id != provider.id
            ):
                raise PermissionError(
                    "You cannot manage another provider's booking."
                )

            if (
                new_status == "active"
                and booking.status != "provider_confirmed"
            ):
                raise ValueError(
                    "Only confirmed bookings can be activated."
                )

            if (
                new_status == "completed"
                and booking.status != "active"
            ):
                raise ValueError(
                    "Only active rentals can be completed."
                )

            booking.status = new_status

            session.flush()

            return {
                "id": booking.id,
                "status": booking.status
            }

    @staticmethod
    def mock_pay(customer, booking_id):
        """
        Demo payment only; no real money is charged.
        """

        BookingService._require_role(
            customer,
            "customer"
        )

        with session_scope() as session:

            booking = BookingRepository.get_by_id(
                session,
                int(booking_id)
            )

            if booking is None:
                raise ValueError(
                    "Booking not found."
                )

            if booking.customer_id != customer.id:
                raise PermissionError(
                    "You cannot pay for another customer's booking."
                )

            if booking.status != "provider_confirmed":
                raise ValueError(
                    "Only confirmed bookings can be marked as paid."
                )

            if booking.payment_status != "unpaid":
                raise ValueError(
                    "This booking has already been processed."
                )

            booking.payment_status = "mock_paid"

            session.flush()

            return {
                "id": booking.id,
                "payment_status": booking.payment_status,
                "message": (
                    "Demo payment successful. "
                    "No real money was charged."
                ),
            }
