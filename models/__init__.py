"""SQLAlchemy model registry."""
from models.user import User
from models.vehicle import Vehicle
from models.booking import Booking
__all__ = ["User", "Vehicle", "Booking"]