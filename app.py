import streamlit as st

from config.settings import settings
from auth.session import current_user, logout_user

from ui.pages import (
    auth_pages,
    dashboard,
    vehicle_search,
    provider_vehicles,
    customer_bookings,
    provider_bookings,
    admin_bookings,
)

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

        if user:
            st.success(f"Signed in: {user.full_name}")
            st.caption(f"Role: {user.role.title()}")

            if st.button("Sign out", use_container_width=True):
                logout_user()
                st.rerun()

    if user is None:
        pages = [
            st.Page(
                auth_pages.login,
                title="Sign in",
                icon="🔐",
                default=True,
                url_path="sign-in",
            ),
            st.Page(
                auth_pages.register,
                title="Register",
                icon="📝",
                url_path="register",
            ),
        ]

        st.navigation(pages, position="sidebar").run()
        return

    role = user.role.lower()

    if role == "customer":
        pages = {
            "Emergency Services": [
                st.Page(
                    customer_bookings.render,
                    title="Emergency Assistance",
                    icon="🚨",
                    default=True,
                    url_path="emergency-assistance",
                ),
                st.Page(
                    dashboard.render,
                    title="Dashboard",
                    icon="📊",
                    url_path="customer-dashboard",
                ),
                st.Page(
                    auth_pages.profile,
                    title="My Profile",
                    icon="👤",
                    url_path="customer-profile",
                ),
            ],
            "My Activity": [
                st.Page(
                    customer_bookings.render,
                    title="My Requests & Bookings",
                    icon="📋",
                    url_path="my-requests-bookings",
                ),
            ],
        }

    elif role == "provider":
        pages = {
            "Workspace": [
                st.Page(
                    dashboard.render,
                    title="Dashboard",
                    icon="📊",
                    default=True,
                    url_path="provider-dashboard",
                ),
                st.Page(
                    provider_bookings.render,
                    title="Booking Requests",
                    icon="📋",
                    url_path="provider-booking-requests",
                ),
                st.Page(
                    provider_vehicles.render,
                    title="My Vehicle Inventory",
                    icon="🚗",
                    url_path="provider-vehicle-inventory",
                ),
                st.Page(
                    auth_pages.profile,
                    title="My Profile",
                    icon="👤",
                    url_path="provider-profile",
                ),
            ]
        }

    elif role == "admin":
        pages = {
            "Workspace": [
                st.Page(
                    dashboard.render,
                    title="Dashboard",
                    icon="📊",
                    default=True,
                    url_path="admin-dashboard",
                ),
                st.Page(
                    admin_bookings.render,
                    title="All Bookings",
                    icon="📋",
                    url_path="admin-all-bookings",
                ),
                st.Page(
                    auth_pages.profile,
                    title="My Profile",
                    icon="👤",
                    url_path="admin-profile",
                ),
            ]
        }

    else:
        st.error("Your account has an invalid role.")
        st.stop()

    st.navigation(pages, position="sidebar").run()


if __name__ == "__main__":
    main()
