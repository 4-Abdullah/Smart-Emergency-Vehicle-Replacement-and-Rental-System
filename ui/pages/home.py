"""Application home page."""

import streamlit as st


def render() -> None:
    """Render the application landing page."""
    st.caption("SMART EMERGENCY MOBILITY")
    st.title("Your journey doesn't have to stop.")
    st.markdown(
        """
        Unexpected vehicle breakdown?

        Find a suitable replacement vehicle from nearby rental
        providers and continue your journey while your original
        vehicle is being repaired.
        """
    )

    st.divider()
    st.subheader("Our replacement vehicles")

    car_col, motorcycle_col, scooter_col = st.columns(3)

    with car_col:
        with st.container(border=True):
            st.subheader("🚗 Cars")
            st.write("Find replacement cars for everyday travel.")

    with motorcycle_col:
        with st.container(border=True):
            st.subheader("🏍️ Motorcycles")
            st.write("Find motorcycles for your daily commute.")

    with scooter_col:
        with st.container(border=True):
            st.subheader("🛵 Scooters")
            st.write("Find convenient scooter alternatives.")

    st.divider()
    st.subheader("How the service works")

    steps = [
        ("01", "Report your breakdown",
         "Tell us where your vehicle stopped working."),
        ("02", "Find a replacement",
         "Explore suitable vehicles from rental providers."),
        ("03", "Submit your request",
         "Choose rental dates and review the estimated price."),
        ("04", "Get provider confirmation",
         "Your booking is confirmed only after provider acceptance."),
    ]

    for number, title, description in steps:
        with st.container(border=True):
            st.markdown(f"**{number} — {title}**")
            st.caption(description)

    st.divider()
    st.info(
        "Development preview: Vehicle discovery, registration and "
        "booking functionality will be introduced in upcoming phases."
    )
