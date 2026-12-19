"""Main Streamlit application entry point.

Unauthenticated visitors can access only Sign in and Register.
All application pages are added to navigation after authentication.
"""
import streamlit as st

from config.settings import settings
from auth.session import current_user, logout_user
from ui.pages import auth_pages, dashboard
from utils.logger import configure_logging

st.set_page_config(page_title=settings.app_name, page_icon="🚗", layout="wide")
configure_logging(settings.log_level)


def main():
    user = current_user()

    with st.sidebar:
        st.markdown("## 🚗 Smart Rental")
        st.caption("Emergency Vehicle Replacement System")
        if user:
            st.success(f"Signed in: {user.full_name}")
            st.caption(f"Role: {user.role.title()}")
            st.divider()
            if st.button("Sign out", use_container_width=True):
                logout_user()
                st.rerun()
        else:
            st.info("Sign in or create an account to access the application.")

    if user is None:
        # Deliberately expose no application pages or system tools to visitors.
        pages = [
            st.Page(auth_pages.login, title="Sign in", icon="🔐",
                    default=True, url_path="login"),
            st.Page(auth_pages.register, title="Register", icon="📝",
                    url_path="register"),
        ]
        st.navigation(pages, position="sidebar").run()
        return

    # Authenticated users can see application functions.
    # Page-level authorization must still protect role-specific operations.
    pages = {
        "Workspace": [
            st.Page(dashboard.render, title="Dashboard", icon="📊",
                    default=True, url_path="dashboard"),
            st.Page(auth_pages.profile, title="My profile", icon="👤",
                    url_path="profile"),
        ],
    }
    st.navigation(pages, position="sidebar").run()


if __name__ == "__main__":
    main()
