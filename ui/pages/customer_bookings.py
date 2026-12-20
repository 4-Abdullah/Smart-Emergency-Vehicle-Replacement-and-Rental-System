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
    if isinstance(obj, dict):
        return obj.get(key, default)

    return getattr(obj, key, default)


def _format_vehicle(vehicle, provider_name):
    make = _get_value(vehicle, "make", "")
    model = _get_value(vehicle, "model", "")
    vehicle_id = _get_value(vehicle, "id")
    category = _get_value(vehicle, "category", "vehicle")
    location = _get_value(vehicle, "location", "Location unavailable")
    daily_rate = _get_value(vehicle, "daily_rate", 0)

    name = (
        f"{make} {model}".strip()
        if make and model
        else f"Vehicle #{vehicle_id}"
    )

    return (
        f"{name} | {category.title()} | {location} | "
        f"{daily_rate}/day | Provider: {provider_name}"
    )


def _load_available_vehicles():
    try:
        results = VehicleService.search_vehicles(
            available_only=True
        )

        return [
            (vehicle, provider_name)
            for vehicle, provider_name in results
            if (
                _get_value(vehicle, "is_active", False)
                and _get_value(vehicle, "is_available", False)
            )
        ]

    except Exception as exc:
        st.error(f"Unable to load available vehicles: {exc}")
        return []


def _show_booking_card(booking, index):
    status = booking.get("status", "pending_provider")

    icon = STATUS_ICONS.get(status, "📌")
    label = STATUS_LABELS.get(
        status,
        status.replace("_", " ").title(),
    )

    with st.container(border=True):
        st.subheader(f"Booking #{booking['id']}")

        st.markdown(
            f"**Vehicle:** "
            f"{booking.get('vehicle_name', 'Replacement vehicle')}"
        )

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
            st.write(str(booking.get("total_price", 0)))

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

        payment_status = booking.get("payment_status", "unpaid")

        st.caption(
            f"Payment status: "
            f"{payment_status.replace('_', ' ').title()}"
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


def _render_emergency_request(user):
    st.title("🚨 Emergency Assistance")

    st.write(
        "Report your vehicle breakdown, find a suitable replacement, "
        "and send a booking request to its provider."
    )

    st.divider()

    st.subheader("1. Describe your emergency")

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

        submitted = st.form_submit_button(
            "Find replacement vehicles",
            type="primary",
            use_container_width=True,
        )

    if not submitted:
        return

    if len(breakdown_description.strip()) < 10:
        st.error(
            "Please provide at least 10 characters "
            "in your breakdown description."
        )
        return

    if not breakdown_location.strip():
        st.error("Please enter your breakdown location.")
        return

    st.session_state["emergency_request_details"] = {
        "breakdown_description": breakdown_description.strip(),
        "breakdown_location": breakdown_location.strip(),
        "requested_category": requested_category,
    }

    st.session_state.pop("emergency_selected_vehicle_id", None)


def _render_vehicle_selection(user):
    request_data = st.session_state.get(
        "emergency_request_details"
    )

    if not request_data:
        st.info(
            "First describe your breakdown to find suitable "
            "replacement vehicles."
        )
        return

    st.divider()
    st.subheader("2. Choose a replacement vehicle")

    st.write(
        f"**Breakdown location:** "
        f"{request_data['breakdown_location']}"
    )

    st.write(
        f"**Emergency:** "
        f"{request_data['breakdown_description']}"
    )

    available_vehicles = _load_available_vehicles()

    matching_vehicles = [
        (vehicle, provider_name)
        for vehicle, provider_name in available_vehicles
        if (
            _get_value(vehicle, "category")
            == request_data["requested_category"]
        )
    ]

    if not matching_vehicles:
        st.warning(
            "No available vehicles match this category. "
            "Please try again later or select another category."
        )
        return

    vehicles_by_id = {
        _get_value(vehicle, "id"): (vehicle, provider_name)
        for vehicle, provider_name in matching_vehicles
    }

    selected_vehicle_id = st.selectbox(
        "Available replacement vehicles",
        list(vehicles_by_id.keys()),
        format_func=lambda vehicle_id: _format_vehicle(
            vehicles_by_id[vehicle_id][0],
            vehicles_by_id[vehicle_id][1],
        ),
        key="emergency_selected_vehicle_id",
    )

    selected_vehicle, provider_name = vehicles_by_id[
        selected_vehicle_id
    ]

    st.info(
        f"**Selected provider:** {provider_name}\n\n"
        f"**Daily rental rate:** "
        f"{_get_value(selected_vehicle, 'daily_rate', 0)}"
    )

    st.subheader("3. Select your rental period")

    col1, col2 = st.columns(2)

    with col1:
        pickup_date = st.date_input(
            "Pickup date",
            value=date.today(),
            min_value=date.today(),
            key="emergency_pickup_date",
        )

    with col2:
        return_date = st.date_input(
            "Return date",
            value=date.today(),
            min_value=date.today(),
            key="emergency_return_date",
        )

    if return_date <= pickup_date:
        st.warning("Return date must be later than pickup date.")
        return

    rental_days = (return_date - pickup_date).days
    daily_rate = _get_value(selected_vehicle, "daily_rate", 0)
    estimated_total = daily_rate * rental_days

    st.metric(
        "Estimated rental cost",
        f"{estimated_total}",
        f"{rental_days} day(s) × {daily_rate}/day",
    )

    st.caption(
        "The provider must approve your request. "
        "The final amount is calculated by the booking service."
    )

    if st.button(
        "Submit emergency booking request",
        type="primary",
        use_container_width=True,
    ):
        request_payload = {
            **request_data,
            "vehicle_id": selected_vehicle_id,
            "pickup_date": pickup_date,
            "return_date": return_date,
        }

        try:
            booking = BookingService.create_request(
                user,
                request_payload,
            )

            st.success(
                f"Emergency request #{booking['id']} "
                "submitted successfully."
            )

            st.session_state.pop(
                "emergency_request_details",
                None,
            )
            st.session_state.pop(
                "emergency_selected_vehicle_id",
                None,
            )

            st.rerun()

        except Exception as exc:
            st.error(f"Unable to submit request: {exc}")


def _render_booking_history(user):
    st.title("📋 My Requests & Bookings")

    try:
        bookings = BookingService.customer_bookings(user)

    except Exception as exc:
        st.error(f"Unable to load your bookings: {exc}")
        return

    if not bookings:
        st.info(
            "You haven't submitted any emergency replacement "
            "requests yet."
        )
        return

    bookings = sorted(
        bookings,
        key=lambda item: str(item.get("created_at") or ""),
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


def render_emergency_assistance():
    require_login()

    user = current_user()

    if _get_value(user, "role") != "customer":
        st.error("This page is available to customers only.")
        st.stop()

    _render_emergency_request(user)
    _render_vehicle_selection(user)


def render_booking_history():
    require_login()

    user = current_user()

    if _get_value(user, "role") != "customer":
        st.error("This page is available to customers only.")
        st.stop()

    _render_booking_history(user)
