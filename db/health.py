from sqlalchemy import text
from db.session import engine


def check_database_connection() -> tuple[bool, str]:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True, "Connected to the configured PostgreSQL database."
    except Exception as exc:
        # Return a concise error; avoid printing credentials / full connection URL.
        return False, f"{type(exc).__name__}: {exc}"
