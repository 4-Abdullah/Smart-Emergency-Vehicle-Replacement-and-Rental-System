"""Main Streamlit application entry point."""
import streamlit as st
from config.settings import settings
from ui.pages import home, system_status, auth_pages, dashboard
from auth.session import current_user, logout_user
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

    public_pages = [
        st.Page(home.render, title="Home", icon="🏠", default=True, url_path="home"),
        st.Page(auth_pages.login, title="Sign in", icon="🔐", url_path="login"),
        st.Page(auth_pages.register, title="Register", icon="📝", url_path="register"),
    ]
    protected_pages = [
        st.Page(dashboard.render, title="Dashboard", icon="📊", url_path="dashboard"),
        st.Page(auth_pages.profile, title="My profile", icon="👤", url_path="profile"),
    ]
    pages = {"Explore": public_pages}
    if user:
        pages["Account"] = protected_pages
    pages["System"] = [st.Page(system_status.render, title="System Status", icon="⚙️", url_path="system-status")]

    selected = st.navigation(pages, position="sidebar")
    with st.sidebar:
        if user and st.button("Sign out", use_container_width=True):
            logout_user()
            st.rerun()
        st.divider()
        st.caption("Smart Emergency Rental | Phase 2")
    selected.run()

if __name__ == "__main__":
    main()
