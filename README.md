# Smart Emergency Rental

A shared online application for customers, rental providers, and administrators.
The deployed Streamlit app connects to one hosted Supabase PostgreSQL database,
so all users see the same bookings and records.

## Architecture

Browser users -> Streamlit Community Cloud -> Python / SQLAlchemy -> Supabase PostgreSQL

There is no local PostgreSQL requirement and no Docker requirement. Local development
runs the Streamlit app on your computer but connects to the same Supabase database.

## 1. Create the Supabase database

1. Create a project at https://supabase.com/.
2. Open the project dashboard and choose **Connect**.
3. Select **Session Pooler** and the **SQLAlchemy** connection format.
4. Copy the generated connection details exactly (host, port, username, database).
5. Put the URL in the form below. Keep the generated Session Pooler host and port;
   change only the driver prefix to `postgresql+psycopg://` if Supabase shows
   `postgresql://`.

   `postgresql+psycopg://USER:PASSWORD@HOST:PORT/postgres`

If your password contains URL-reserved characters (such as `@`, `:`, `/`, `#`, or `%`),
URL-encode the password before placing it in the connection URL. Do not share or commit
the connection string.

Session Pooler is the IPv4-compatible option for networks where direct connections
are not available over IPv4. Use the exact pooler details shown for your project.

## 2. Run locally (no local database server)

1. Install Python 3.11 or newer.
2. Create and activate a virtual environment:
   - Windows PowerShell: `py -m venv .venv` then `.venv\Scripts\Activate.ps1`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env`.
5. Replace `DATABASE_URL` in `.env` with your Supabase Session Pooler URL.
6. Test the connection: `python -m scripts.check_db`
7. Apply migrations: `python -m scripts.init_db`
8. Start the app: `streamlit run app.py`

## 3. Deploy online with GitHub and Streamlit Community Cloud

1. Create a GitHub repository and upload this project.
2. Confirm `.env` is not committed. Never commit passwords, API keys, or `.streamlit/secrets.toml`.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Create an app, select your repository, branch, and `app.py`.
5. In the app's **Settings -> Secrets**, add:

   ```toml
   DATABASE_URL = "postgresql+psycopg://USER:PASSWORD@HOST:PORT/postgres"
   APP_ENV = "production"
   LOG_LEVEL = "INFO"
   AUTO_MIGRATE = "false"
   ```

6. Save secrets and deploy. The app will use the same Supabase database as local development.

## 4. Database migrations

Schema changes are managed by Alembic. Apply migrations once per release/deployment:

`python -m scripts.init_db`

Do not use `Base.metadata.create_all()` as a substitute for production migrations.
The Phase 1 baseline intentionally creates no business tables; later phases add
users, providers, vehicles, bookings, and related tables through versioned migrations.

Keep `AUTO_MIGRATE=false` in hosted deployments. Running migrations automatically
from every Streamlit app process can cause competing migration attempts.

## 5. Connection troubleshooting

- **Missing DATABASE_URL**: set it in `.env` locally or Streamlit Cloud Secrets online.
- **Authentication failed**: verify the Supabase database password; URL-encode special characters.
- **Connection refused / timeout**: copy the current Session Pooler host and port from
  Supabase Connect; do not substitute the direct database host.
- **Driver error**: ensure the URL starts with `postgresql+psycopg://` and dependencies
  were installed from `requirements.txt`.
- **Connection test**: run `python -m scripts.check_db`.

## Security notes

- Never commit `.env`, Streamlit secrets, or database credentials.
- Use Supabase Row Level Security for direct client access if that is introduced later.
  This Python server-side app should access the database using its server-side connection
  secret and enforce user roles in application code.
- Use a least-privilege database role for production once the schema and access model
  are established. Do not expose a service-role key in browser code.
