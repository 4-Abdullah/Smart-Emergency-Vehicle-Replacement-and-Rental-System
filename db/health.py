"""Database connection health checks."""

import logging

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from db.session import engine

logger = logging.getLogger(__name__)


def check_database_connection() -> tuple[bool, str]:
    """Check database connectivity and return a safe status message."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True, "Database connection successful."
    except SQLAlchemyError:
        logger.exception("Database connection failed.")
        return False, (
            "Database connection unavailable. "
            "Check your database configuration."
        )
