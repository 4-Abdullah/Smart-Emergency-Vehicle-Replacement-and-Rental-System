# Smart Emergency Vehicle Replacement and Rental System

A Python and Streamlit application that helps people find replacement
vehicles when their original vehicles break down.

## Technology stack

- Python 3.11+
- Streamlit
- PostgreSQL
- SQLAlchemy
- Psycopg 3
- Argon2
- Pytest

## Local setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows PowerShell:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   Linux/macOS:

   ```bash
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`.

4. Start PostgreSQL:

   ```bash
   docker compose up -d db
   ```

5. Check database connectivity:

   ```bash
   python -m scripts.check_db
   ```

6. Start Streamlit:

   ```bash
   streamlit run app.py
   ```

Open http://localhost:8501.

## Testing

```bash
pytest -v
pytest --cov=. --cov-report=term-missing
```

## Database initialization

Docker Compose creates the development PostgreSQL database.
This Phase 1 foundation checks connectivity but does not yet create
application tables. SQLAlchemy models and Alembic migrations will be
introduced in subsequent phases.

## Deployment

Deploy `app.py` through Streamlit Community Cloud and use a separately
hosted PostgreSQL database. Configure `DATABASE_URL` and other secrets
in the Streamlit application settings.

Do not commit `.env` or `.streamlit/secrets.toml`.

## Development status

Phase 1: Project foundation and navigation.

Upcoming:
- User registration and authentication
- Vehicle inventory and search
- Emergency breakdown reporting
- Rental booking workflow
- Provider confirmation
- Administrative dashboard
