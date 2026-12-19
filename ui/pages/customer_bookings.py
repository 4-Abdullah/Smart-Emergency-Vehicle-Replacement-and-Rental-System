
from datetime import date

import streamlit as st

from auth.permissions import require_login
from auth.session import current_user

from services.booking_service import BookingService
from services.vehicle_service import VehicleService


STATUS_LABELS = {
    "pending_provider": "Awaiting provider response",
    "provider_confirmed": "Confirmed",
    "rejected": "Rejected",
    "active": "Rental in progress",
    "completed": "Completed",
    "cancelled": "Cancelled",
}

STATUS_ICONS = {
    "pending_provider": "⏳",
    "provider_confirmed": "✅",
    "rejected": "❌",
    "active": "🚗",
    "completed": "🏁",
    "cancelled": "🚫",
}


def _get_value(obj, key, default=None):
    """Read a value from either a dictionary or an ORM object."""
    if isinstance(obj, dict):
        return obj.get(key, default)

    return getattr(obj, key, default)


def _format_vehicle(vehicle, provider_name):
    """Create a readable vehicle option."""
    name = (
        f"{vehicle.make} {vehicle.model}"
        if vehicle.make and vehicle.model
        else f"Vehicle #{vehicle.id}"
    )

    return (
        f"{name} | {vehicle.category.title()} | "
        f"{vehicle.location} | {vehicle.daily_rate}/day "
        f"| Provider: {provider_name}"
    )


def _load_available_vehicles():
    """Load vehicles currently available for customer requests."""
    try:
        results = VehicleService.search_vehicles(
            available_only=True
        )

        return [
            (vehicle, provider_name)
            for vehicle, provider_name in results
            if vehicle.is_active and vehicle.is_available
        ]

    except Exception as exc:
        st.error(f"Unable to load available vehicles: {exc}")
        return []


def _show_booking_card(booking, index):
    """Display an individual customer booking."""
    status = booking.get("status", "pending_provider")

    icon = STATUS_ICONS.get(status, "📌")
    label = STATUS_LABELS.get(status, status.replace("_", " ").title())

    vehicle_name = booking.get("vehicle_name", "Replacement vehicle")

    with st.container(border=True):
        st.subheader(f"Booking #{booking['id']}")

        st.markdown(f"**Vehicle:** {vehicle_name}")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Pickup date**")
            st.write(str(booking.get("pickup_date", "N/A")))

        with col2:
            st.write("**Return date**")
            st.write(str(booking.get("return_date", "N/A")))

        col3, col4 = st.columns(2)

        with col3:
            st.write("**Rental duration**")
            st.write(f"{booking.get('rental_days', 0)} day(s)")

        with col4:
            st.write("**Estimated total**")
            st.write(f"{booking.get('total_price', 0)}")

        st.markdown(f"**Status:** {icon} {label}")

        st.write(
            f"**Provider:** "
            f"{booking.get('other_name') or 'Not available'}"
        )

        st.write(
            f"**Breakdown location:** "
            f"{booking.get('breakdown_location', 'N/A')}"
        )

        st.write(
            f"**Breakdown description:** "
            f"{booking.get('breakdown_description', 'N/A')}"
        )

        provider_note = booking.get("provider_note")

        if provider_note:
            st.info(f"Provider note: {provider_note}")

        st.caption(
            f"Payment status: "
            f"{booking.get('payment_status', 'unpaid').replace('_', ' ').title()}"
        )

        if status in ("pending_provider", "provider_confirmed"):
            if st.button(
                "Cancel booking",
                key=f"cancel_booking_{booking['id']}_{index}",
                type="secondary",
            ):
                try:
                    BookingService.cancel_customer_booking(
                        current_user(),
                        booking["id"],
                    )

                    st.success("Booking cancelled successfully.")
                    st.rerun()

                except Exception as exc:
                    st.error(f"Unable to cancel booking: {exc}")


def render():
    """Customer emergency request and booking history page."""

    require_login()

    user = current_user()

    if _get_value(user, "role") != "customer":
        st.error("This page is available to customers only.")
        st.stop()

    st.title("🚨 Emergency Replacement Request")

    st.write(
        "Report your vehicle breakdown and request a replacement "
        "vehicle from an available provider."
    )

    st.divider()

    # --------------------------------------------------
    # Available vehicles
    # --------------------------------------------------

    st.subheader("1. Select a replacement vehicle")

    available_vehicles = _load_available_vehicles()

    if not available_vehicles:
        st.warning(
            "There are currently no available vehicles. "
            "Please check again later."
        )
        vehicles_by_id = {}
    else:
        vehicles_by_id = {
            vehicle.id: (vehicle, provider_name)
            for vehicle, provider_name in available_vehicles
        }

    # --------------------------------------------------
    # Emergency request form
    # --------------------------------------------------

    st.subheader("2. Describe your emergency")

    with st.form("customer_emergency_booking_form"):

        breakdown_description = st.text_area(
            "What happened to your vehicle?",
            placeholder=(
                "Example: My car broke down due to engine failure "
                "and cannot be driven."
            ),
            help="Please provide at least 10 characters.",
        )

        breakdown_location = st.text_input(
            "Breakdown location",
            placeholder="Enter city, area, or pickup address",
        )

        category_options = {
            "Car": "car",
            "Motorcycle": "motorcycle",
            "Scooter": "scooter",
        }

        selected_category_label = st.selectbox(
            "Replacement vehicle category",
            list(category_options.keys()),
        )

        requested_category = category_options[
            selected_category_label
        ]

        # Only display vehicles matching the selected category.
        matching_vehicle_ids = [
            vehicle_id
            for vehicle_id, (vehicle, _) in vehicles_by_id.items()
            if vehicle.category == requested_category
        ]

        if matching_vehicle_ids:
            selected_vehicle_id = st.selectbox(
                "Choose your replacement vehicle",
                matching_vehicle_ids,
                format_func=lambda vehicle_id: _format_vehicle(
                    vehicles_by_id[vehicle_id][0],
                    vehicles_by_id[vehicle_id][1],
                ),
            )

            selected_vehicle = vehicles_by_id[selected_vehicle_id][0]

            st.caption(
                f"Selected daily rental rate: "
                f"{selected_vehicle.daily_rate}"
            )

        else:
            selected_vehicle_id = None
            st.info(
                f"No available {selected_category_label.lower()} "
                "listings were found."
            )

        st.markdown("**Rental period**")

        date_col1, date_col2 = st.columns(2)

        with date_col1:
            pickup_date = st.date_input(
                "Pickup date",
                value=date.today(),
                min_value=date.today(),
            )

        with date_col2:
            return_date = st.date_input(
                "Return date",
                value=date.today(),
                min_value=date.today(),
            )

        submitted = st.form_submit_button(
            "Submit emergency request",
            type="primary",
            use_container_width=True,
            disabled=not bool(matching_vehicle_ids),
        )

        if submitted:

            if not breakdown_description.strip():
                st.error("Please describe your vehicle breakdown.")

            elif len(breakdown_description.strip()) < 10:
                st.error(
                    "Please provide at least 10 characters "
                    "in your breakdown description."
                )

            elif not breakdown_location.strip():
                st.error("Please enter your breakdown location.")

            elif selected_vehicle_id is None:
                st.error("Please select an available replacement vehicle.")

            elif return_date <= pickup_date:
                st.error(
                    "Return date must be later than pickup date."
                )

            else:
                request_data = {
                    "breakdown_description": breakdown_description.strip(),
                    "breakdown_location": breakdown_location.strip(),
                    "requested_category": requested_category,
                    "vehicle_id": selected_vehicle_id,
                    "pickup_date": pickup_date,
                    "return_date": return_date,
                }

                try:
                    booking = BookingService.create_request(
                        user,
                        request_data,
                    )

                    st.success(
                        f"Emergency request #{booking['id']} "
                        "submitted successfully!"
                    )

                    st.info(
                        "Your request is now waiting for the "
                        "vehicle provider's response."
                    )

                    st.rerun()

                except Exception as exc:
                    st.error(f"Unable to submit request: {exc}")

    # --------------------------------------------------
    # Customer booking history
    # --------------------------------------------------

    st.divider()

    st.subheader("3. My booking requests")

    try:
        bookings = BookingService.customer_bookings(user)

    except Exception as exc:
        st.error(f"Unable to load your bookings: {exc}")
        bookings = []

    if not bookings:
        st.info(
            "You haven't submitted any emergency replacement "
            "requests yet."
        )

    else:
        # Newest booking first.
        bookings = sorted(
            bookings,
            key=lambda item: item.get("created_at") or "",
            reverse=True,
        )

        status_filter = st.selectbox(
            "Filter bookings by status",
            ["All", *STATUS_LABELS.keys()],
            format_func=lambda value: (
                "All bookings"
                if value == "All"
                else STATUS_LABELS[value]
            ),
        )

        filtered_bookings = [
            booking
            for booking in bookings
            if (
                status_filter == "All"
                or booking.get("status") == status_filter
            )
        ]

        st.caption(
            f"Showing {len(filtered_bookings)} of "
            f"{len(bookings)} booking(s)."
        )

        for index, booking in enumerate(filtered_bookings):
            _show_booking_card(booking, index)
