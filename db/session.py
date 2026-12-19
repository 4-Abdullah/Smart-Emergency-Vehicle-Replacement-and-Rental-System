from __future__ import annotations

from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config.settings import settings


def normalize_database_url(url: str) -> str:
    if not url:
        raise RuntimeError(
            "DATABASE_URL is missing. Configure it in .env for local development "
            "or Streamlit Cloud Secrets for deployment."
        )
    # Supabase's SQLAlchemy connection string may use postgresql:// by default.
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    if not url.startswith("postgresql+psycopg://"):
        raise ValueError("DATABASE_URL must be a PostgreSQL URL using psycopg 3.")
    return url


engine = create_engine(
    normalize_database_url(settings.database_url),
    pool_pre_ping=True,
    pool_size=3,
    max_overflow=2,
    pool_recycle=1800,
    connect_args={"connect_timeout": 10},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@contextmanager
def session_scope():
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
