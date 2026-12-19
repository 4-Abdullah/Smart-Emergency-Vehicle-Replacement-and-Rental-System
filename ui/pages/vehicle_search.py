import streamlit as st

from auth.permissions import require_login
from services.vehicle_service import VehicleService


def render():
    require_login()

    st.title("🚗 Browse Vehicles")
    st.write("Find vehicles available for rental.")

    with st.expander("Search filters", expanded=True):
        col1, col2 = st.columns(2)

        with col1:
            category = st.selectbox(
                "Vehicle category",
                ["All", "car", "motorcycle", "scooter"]
            )

            location = st.text_input(
                "Location",
                placeholder="e.g. Lahore"
            )

        with col2:
            min_price = st.number_input(
                "Minimum daily price",
                min_value=0.0,
                value=0.0
            )

            max_price = st.number_input(
                "Maximum daily price (0 = no limit)",
                min_value=0.0,
                value=0.0
            )

        available_only = st.checkbox(
            "Show available vehicles only",
            value=True
        )

    try:
        results = VehicleService.search_vehicles(
            category=category,
            location=location.strip() or None,
            min_price=min_price if min_price > 0 else None,
            max_price=max_price if max_price > 0 else None,
            available_only=available_only
        )
    except Exception as exc:
        st.error(f"Could not load vehicle listings: {exc}")
        return

    st.subheader(f"{len(results)} vehicle(s) found")

    if not results:
        st.info("No vehicles match your search.")
        return

    for vehicle, provider_name in results:
        with st.container(border=True):
            col1, col2 = st.columns([1, 2])

            with col1:
                if vehicle.image_url:
                    st.image(vehicle.image_url, use_container_width=True)
                else:
                    st.markdown("### 🚘")

            with col2:
                st.subheader(
                    f"{vehicle.year} {vehicle.make} {vehicle.model}"
                )

                st.write(
                    f"**Category:** {vehicle.category.title()}  \n"
                    f"**Location:** {vehicle.location}  \n"
                    f"**Provider:** {provider_name}  \n"
                    f"**Daily price:** {vehicle.daily_rate:,.2f}"
                )

                if vehicle.is_available:
                    st.success("Available")
                else:
                    st.warning("Currently unavailable")

                if vehicle.description:
                    st.write(vehicle.description)

                if st.button(
                    "View details",
                    key=f"vehicle_details_{vehicle.id}"
                ):
                    st.session_state["selected_vehicle_id"] = vehicle.id
                    st.rerun()

    selected_id = st.session_state.get("selected_vehicle_id")

    if selected_id:
        st.divider()
        _render_selected_vehicle(selected_id)


def _render_selected_vehicle(vehicle_id):
    result = VehicleService.get_vehicle(vehicle_id)

    if result is None:
        st.warning("This vehicle listing could not be found.")
        st.session_state.pop("selected_vehicle_id", None)
        return

    vehicle, provider_name = result

    st.header("Vehicle details")

    if vehicle.image_url:
        st.image(vehicle.image_url, width=450)

    st.subheader(f"{vehicle.year} {vehicle.make} {vehicle.model}")

    col1, col2 = st.columns(2)

    with col1:
        st.write(f"**Category:** {vehicle.category.title()}")
        st.write(f"**Location:** {vehicle.location}")
        st.write(f"**Provider:** {provider_name}")

    with col2:
        st.write(f"**Daily price:** {vehicle.daily_rate:,.2f}")
        st.write(f"**Transmission:** {vehicle.transmission or 'Not specified'}")
        st.write(f"**Fuel:** {vehicle.fuel_type or 'Not specified'}")
        st.write(f"**Seats:** {vehicle.seats or 'Not specified'}")

    st.write(vehicle.description or "No description provided.")

    if vehicle.is_available:
        st.success("This vehicle is currently available.")
    else:
        st.warning("This vehicle is currently unavailable.")

    if st.button("Close details"):
        st.session_state.pop("selected_vehicle_id", None)
        st.rerun()