# Smart Emergency Rental

Shared Streamlit application for customers, rental providers, and administrators, backed by Supabase PostgreSQL.

## Phase 2: Authentication and user management

- Customer and rental-provider registration.
- Email/password sign-in and sign-out.
- Argon2 password hashing.
- Profile name and phone editing.
- Server-side role field and account-active check.
- Admin role cannot be selected during public registration.

## Architecture

Browser -> Streamlit Community Cloud -> Python services/repositories -> SQLAlchemy -> Supabase PostgreSQL.
No Docker or local PostgreSQL server is required. Local development uses the hosted Supabase database.

## Setup

1. Create a Supabase project.
2. In Supabase **Connect**, choose **Session Pooler** and **SQLAlchemy**. Keep the generated host, port, username and database; use `postgresql+psycopg://` as the SQLAlchemy driver prefix.
3. Copy `.env.example` to `.env` and set `DATABASE_URL` to your connection string. URL-encode special characters in the password.
4. Install Python 3.11+ and dependencies: `pip install -r requirements.txt`.
5. Test: `python -m scripts.check_db`.
6. Apply schema migrations: `python -m scripts.init_db`.
7. Run: `streamlit run app.py`.

## Create the first administrator

1. Register a normal account through the app.
2. From a trusted terminal with the Supabase `DATABASE_URL` configured, run `python -m scripts.promote_admin`.
3. Enter that account's email and type `PROMOTE` when prompted.
Never expose admin promotion as a public UI feature. Restrict access to the database credentials and trusted terminal.

## Deploy to Streamlit Community Cloud

Push the project to GitHub and deploy `app.py` through https://share.streamlit.io/.
In app Settings -> Secrets, configure:

```toml
DATABASE_URL = "postgresql+psycopg://USER:PASSWORD@HOST:PORT/postgres"
APP_ENV = "production"
LOG_LEVEL = "INFO"
AUTO_MIGRATE = "false"
```

Run `python -m scripts.init_db` once for each schema release before deploying the new app version. Do not run migrations concurrently from app workers. Never commit `.env` or `.streamlit/secrets.toml`.

## Important security notes

- Passwords are stored as Argon2 hashes, never plaintext.
- Public registration permits only `customer` and `provider`; admin assignment is an explicit trusted-operator action.
- Application authorization must be enforced in Python services/pages, not by hiding navigation alone.
- The current Phase 2 scope is authentication/profile foundation. Email verification, password reset, rate limiting, MFA, provider business verification, and fine-grained admin workflows are not yet implemented.
- Do not expose the database URL or any privileged database credentials to browser-side code.


## Access control and sign-in gate

Unauthenticated visitors see only the Sign in and Register pages. The application
dashboard and profile page are added to Streamlit navigation only after a valid
account session is loaded from the database. Signing out clears the session and
returns the visitor to the sign-in screen. Keep authorization checks in each
protected page/service as features are added; hiding navigation alone is not a
security boundary.
