from alembic import command
from alembic.config import Config


def main():
    config = Config("alembic.ini")
    command.upgrade(config, "head")
    print("Database schema is up to date (Alembic head).")


if __name__ == "__main__":
    main()
