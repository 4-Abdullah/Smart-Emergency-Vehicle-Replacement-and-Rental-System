import streamlit as st

from auth.permissions import require_role
from services.vehicle_service import VehicleService


def render():
    provider = require_role("provider", "admin")

    st.title("🚘 My Vehicle Inventory")
    st.write("Add vehicles and manage your rental listings.")

    with st.expander("➕ Add a vehicle", expanded=False):
        with st.form("add_vehicle_form"):
            col1, col2 = st.columns(2)

            with col1:
                category = st.selectbox(
                    "Category",
                    ["car", "motorcycle", "scooter"]
                )

                make = st.text_input("Make")
                model = st.text_input("Model")
                year = st.number_input(
                    "Year",
                    min_value=1950,
                    max_value=2100,
                    value=2024
                )

                location = st.text_input("Location")

            with col2:
                daily_rate = st.number_input(
                    "Daily rental price",
                    min_value=1.0,
                    value=1000.0
                )

                transmission = st.selectbox(
                    "Transmission",
                    ["", "Manual", "Automatic"]
                )

                fuel_type = st.selectbox(
                    "Fuel type",
                    ["", "Petrol", "Diesel", "Electric", "Hybrid"]
                )

                seats = st.number_input(
                    "Seats",
                    min_value=1,
                    max_value=50,
                    value=4
                )

                image_url = st.text_input(
                    "Image URL (optional)"
                )

            description = st.text_area("Description")

            submitted = st.form_submit_button(
                "Add vehicle",
                use_container_width=True
            )

            if submitted:
                try:
                    VehicleService.create_vehicle(
                        provider,
                        {
                            "category": category,
                            "make": make,
                            "model": model,
                            "year": int(year),
                            "location": location,
                            "daily_rate": daily_rate,
                            "transmission": transmission,
                            "fuel_type": fuel_type,
                            "seats": int(seats),
                            "image_url": image_url,
                            "description": description,
                        }
                    )

                    st.success("Vehicle listing created successfully.")
                    st.rerun()

                except (ValueError, PermissionError) as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error(f"Could not create vehicle: {exc}")

    st.divider()
    st.subheader("Your listings")

    try:
        vehicles = VehicleService.provider_vehicles(provider.id)
    except Exception as exc:
        st.error(f"Could not load your listings: {exc}")
        return

    if not vehicles:
        st.info("You have not added any vehicles yet.")
        return

    for vehicle in vehicles:
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown(
                    f"**{vehicle.year} {vehicle.make} {vehicle.model}**"
                )
                st.write(
                    f"{vehicle.category.title()} · "
                    f"{vehicle.location} · "
                    f"{vehicle.daily_rate:,.2f} per day"
                )

                if vehicle.is_active:
                    st.success("Published")
                else:
                    st.warning("Hidden from customers")

            with col2:
                new_state = not vehicle.is_active

                label = (
                    "Publish listing"
                    if new_state else "Hide listing"
                )

                if st.button(
                    label,
                    key=f"toggle_vehicle_{vehicle.id}"
                ):
                    try:
                        VehicleService.set_listing_state(
                            vehicle.id,
                            provider.id,
                            new_state
                        )
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not update listing: {exc}")