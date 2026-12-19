"""Main application entry point."""

import streamlit as st

from config.settings import settings
from ui.pages import home, system_status
from utils.logger import configure_logging

st.set_page_config(
    page_title=settings.app_name,
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

configure_logging(settings.log_level)


def main() -> None:
    """Initialize application navigation and execute the selected page."""
    with st.sidebar:
        st.markdown("## 🚗 Smart Rental")
        st.caption("Emergency Vehicle Replacement System")
        st.divider()

    pages = {
        "Explore": [
            st.Page(
                home.render,
                title="Home",
                icon="🏠",
                default=True,
                url_path="home",          # ← unique
            ),
        ],
        "System": [
            st.Page(
                system_status.render,
                title="System Status",
                icon="⚙️",
                url_path="system-status", # ← unique
            ),
        ],
    }

    selected_page = st.navigation(pages, position="sidebar")

    with st.sidebar:
        st.divider()
        st.caption("Smart Emergency Rental | MVP")

    selected_page.run()


if __name__ == "__main__":
    main()


# Database connectivity helper (used by the System Status page / diagnostics).
# Run `python -m scripts.check_db` to test the configured Supabase connection.
