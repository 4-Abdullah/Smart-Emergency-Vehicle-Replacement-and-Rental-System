"""Command-line database connection check."""

from db.health import check_database_connection


def main() -> None:
    """Check whether the configured database is available."""
    connected, message = check_database_connection()
    print(message)
    if not connected:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
