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

        st.caption(
            "Emergency Vehicle Replacement System"
        )

        if user:

            st.success(
                f"Signed in: {user.full_name}"
            )

            st.caption(
                f"Role: {user.role.title()}"
            )

            st.divider()

            if st.button(
                "Sign out",
                use_container_width=True
            ):
                logout_user()
                st.rerun()

        else:

            st.info(
                "Sign in or register to access the application."
            )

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

        st.navigation(
            pages,
            position="sidebar"
        ).run()

        return

    role = user.role.lower()

    # CUSTOMER NAVIGATION
    if role == "customer":

        pages = {
            "Workspace": [

                st.Page(
                    vehicle_search.render,
                    title="Browse Vehicles",
                    icon="🚘",
                    default=True,
                    url_path="Browse"
                ),

                st.Page(
                    customer_bookings.render,
                    title="Emergency Request & Bookings",
                    icon="🚨",
                    url_path="CustomerBookings",
                ),

                st.Page(
                    dashboard.render,
                    title="Dashboard",
                    icon="📊",
                    url_path="UserDashboard"
                ),

                st.Page(
                    auth_pages.profile,
                    title="My Profile",
                    icon="👤",
                    url_path="Profile"
                ),
            ]
        }

    # PROVIDER NAVIGATION
    elif role == "provider":

        pages = {
            "Workspace": [

                st.Page(
                    dashboard.render,
                    title="Dashboard",
                    icon="📊",
                    default=True,
                    url_path="Dashboard"
                ),

                st.Page(
                    provider_bookings.render,
                    title="Booking Requests",
                    icon="📋",
                    url_path="ProviderBookings",
                ),

                st.Page(
                    provider_vehicles.render,
                    title="My Vehicle Inventory",
                    icon="🚗",
                    url_path="Inventory"
                ),

                st.Page(
                    auth_pages.profile,
                    title="My Profile",
                    icon="👤",
                    url_path="Profile"
                ),
            ]
        }

    # ADMIN NAVIGATION
    elif role == "admin":

        pages = {
            "Workspace": [

                st.Page(
                    dashboard.render,
                    title="Dashboard",
                    icon="📊",
                    default=True,
                    url_path="Dashboard"
                ),

                st.Page(
                    admin_bookings.render,
                    title="All Bookings",
                    icon="📋",
                    url_path="AllBookings",
                ),

                st.Page(
                    auth_pages.profile,
                    title="My Profile",
                    icon="👤",
                    url_path="Profile"
                ),
            ]
        }

    else:

        st.error(
            "Your account has an invalid role."
        )

        st.stop()

    st.navigation(
        pages,
        position="sidebar"
    ).run()


if __name__ == "__main__":
    main()
