"""Application system status page."""

import streamlit as st

from config.settings import settings
from db.health import check_database_connection


def render() -> None:
    """Display application configuration and database status."""
    st.title("System status")
    st.write(
        "Check whether the application can communicate "
        "with its configured database."
    )

    with st.spinner("Checking database connection..."):
        is_connected, message = check_database_connection()

    if is_connected:
        st.success(message)
        st.metric("Database status", "Connected")
    else:
        st.error(message)
        st.metric("Database status", "Unavailable")

    st.divider()
    st.subheader("Application information")

    col1, col2 = st.columns(2)
    with col1:
        st.write("**Application**")
        st.write(settings.app_name)

    with col2:
        st.write("**Environment**")
        st.write(settings.app_env.capitalize())
