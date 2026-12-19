import streamlit as st

from config.settings import settings
from auth.session import current_user, logout_user
from ui.pages import auth_pages, dashboard
from ui.pages import vehicle_search, provider_vehicles
from utils.logger import configure_logging


st.set_page_config(
    page_title=settings.app_name,
    page_icon="🚗",
    layout="wide"
)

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
            st.info("Sign in or register to access the application.")

    # Visitors can only access authentication pages.
    if user is None:
        pages = [
            st.Page(
                auth_pages.login,
                title="Sign in",
                icon="🔐",
                default=True,
                url_path="login"
            ),
            st.Page(
                auth_pages.register,
                title="Register",
                icon="📝",
                url_path="register"
            ),
        ]

        st.navigation(pages, position="sidebar").run()
        return
    if user.role in {"user"}:
        pages = {
            "Workspace": [
                st.Page(
                    dashboard.render,
                    title="Dashboard",
                    icon="📊",
                    url_path="UserDashboard",          # ← unique
                ),
                st.Page(
                    vehicle_search.render,
                    title="Browse Vehicles",
                    icon="🚘",
                    default=True,
                    url_path="Browse",          # ← unique
                ),
                st.Page(
                    auth_pages.profile,
                    title="My Profile",
                    icon="👤",
                    url_path="userProfile",          # ← unique
                ),
            ]
        }
    
    # Inventory management is only exposed to providers and admins.
    elif user.role in {"provider"}:
        pages["Provider Tools"] = [
            st.Page(
                dashboard.render,
                title="Dashboard",
                icon="📊",
                url_path="providerDashboard",          # ← unique
            ),
            st.Page(
                provider_vehicles.render,
                title="My Vehicle Inventory",
                default=True,
                icon="🚗",
                url_path="Inventory",          # ← unique
            ),
            st.Page(
                auth_pages.profile,
                title="My Profile",
                icon="👤",
                url_path="providerProfile",          # ← unique
            ),
        ]
    elif user.role in {"admin"}:
        pages["Admin Tools"] = [
            st.Page(
                provider_vehicles.render,
                title="My Vehicle Inventory",
                icon="🚗",
                url_path="adminInventory",          # ← unique
            ),
            st.Page(
                dashboard.render,
                title="Dashboard",
                default=True,
                icon="📊",
                url_path="adminDashboard",          # ← unique
            ),
            st.Page(
                auth_pages.profile,
                title="My Profile",
                icon="👤",
                url_path="adminProfile",          # ← unique
            ),
        ]
    
    st.navigation(pages, position="sidebar").run()


if __name__ == "__main__":
    main()