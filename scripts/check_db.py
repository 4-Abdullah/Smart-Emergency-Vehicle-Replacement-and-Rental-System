from db.health import check_database_connection


if __name__ == "__main__":
    ok, message = check_database_connection()
    print(("SUCCESS: " if ok else "FAILED: ") + message)
    raise SystemExit(0 if ok else 1)
