from urllib.parse import urlparse

from db.session import session_scope
from repositories.vehicle_repository import VehicleRepository


VALID_CATEGORIES = {"car", "motorcycle", "scooter"}


class VehicleService:

    @staticmethod
    def create_vehicle(provider, data):
        if provider.role not in {"provider", "admin"}:
            raise PermissionError(
                "Only providers can add vehicle listings."
            )

        category = data.get("category", "").strip().lower()
        make = data.get("make", "").strip()
        model = data.get("model", "").strip()
        location = data.get("location", "").strip()

        if category not in VALID_CATEGORIES:
            raise ValueError("Select a valid vehicle category.")

        if not make or not model or not location:
            raise ValueError(
                "Make, model and location are required."
            )

        year = int(data["year"])
        daily_rate = float(data["daily_rate"])

        if not 1950 <= year <= 2100:
            raise ValueError("Enter a valid vehicle year.")

        if daily_rate <= 0:
            raise ValueError("Daily rental price must be positive.")

        seats = data.get("seats")
        if seats is not None and int(seats) < 1:
            raise ValueError("Seats must be at least 1.")

        image_url = (data.get("image_url") or "").strip()
        if image_url:
            parsed = urlparse(image_url)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValueError("Enter a valid HTTP or HTTPS image URL.")

        vehicle_data = {
            "provider_id": provider.id,
            "category": category,
            "make": make,
            "model": model,
            "year": year,
            "location": location,
            "description": data.get("description"),
            "daily_rate": daily_rate,
            "image_url": image_url or None,
            "transmission": data.get("transmission") or None,
            "fuel_type": data.get("fuel_type") or None,
            "seats": int(seats) if seats else None,
            "is_available": True,
            "is_active": True,
        }

        with session_scope() as session:
            return VehicleRepository.create(session, vehicle_data)

    @staticmethod
    def search_vehicles(**filters):
        with session_scope() as session:
            return VehicleRepository.search(session, **filters)

    @staticmethod
    def provider_vehicles(provider_id):
        with session_scope() as session:
            return VehicleRepository.list_for_provider(
                session, provider_id
            )

    @staticmethod
    def get_vehicle(vehicle_id):
        with session_scope() as session:
            result = VehicleRepository.get_with_provider(
                session, vehicle_id
            )

            if result is None:
                return None

            vehicle, provider_name = result
            return vehicle, provider_name

    @staticmethod
    def set_listing_state(vehicle_id, provider_id, is_active):
        with session_scope() as session:
            return VehicleRepository.update_listing_state(
                session,
                vehicle_id,
                provider_id,
                is_active
            )