"""Read-only booking overview for administrators."""

import streamlit as st

from auth.permissions import require_role
from services.booking_service import BookingService


STATUS_LABELS = {
    "pending_provider": "Awaiting provider",
    "provider_confirmed": "Confirmed",
    "rejected": "Rejected",
    "active": "Rental in progress",
    "completed": "Completed",
    "cancelled": "Cancelled",
}


def _format_date(value):
    if value is None:
        return "—"
    return value.strftime("%d %b %Y") if hasattr(value, "strftime") else str(value)


def _format_datetime(value):
    if value is None:
        return "—"
    return value.strftime("%d %b %Y, %I:%M %p") if hasattr(value, "strftime") else str(value)


def _format_money(value):
    try:
        return f"PKR {float(value):,.2f}"
    except (TypeError, ValueError):
        return "—"


def render():
    admin = require_role("admin")

    st.title("All Bookings")
    st.caption(
        "Administrative, read-only overview of customer emergency replacement bookings."
    )

    try:
        bookings = BookingService.provider_bookings(admin)
    except Exception as exc:
        st.error(f"Could not load bookings: {exc}")
        return

    if not bookings:
        st.info("There are no bookings in the system yet.")
        return

    status_values = ["all", *STATUS_LABELS.keys()]

    selected_status = st.selectbox(
        "Filter by booking status",
        options=status_values,
        format_func=lambda value: (
            "All statuses"
            if value == "all"
            else STATUS_LABELS[value]
        ),
    )

    search_term = st.text_input(
        "Search bookings",
        placeholder="Booking ID, customer, provider, vehicle, or location",
    ).strip().casefold()

    filtered = bookings

    if selected_status != "all":
        filtered = [
            booking
            for booking in filtered
            if booking.get("status") == selected_status
        ]

    if search_term:

        def matches(booking):
            searchable = (
                booking.get("id"),
                booking.get("customer_name"),
                booking.get("provider_name"),
                booking.get("vehicle_name"),
                booking.get("breakdown_location"),
            )

            return any(
                search_term in str(value or "").casefold()
                for value in searchable
            )

        filtered = [
            booking
            for booking in filtered
            if matches(booking)
        ]

    total = len(bookings)

    pending_count = sum(
        booking.get("status") == "pending_provider"
        for booking in bookings
    )

    active_count = sum(
        booking.get("status") == "active"
        for booking in bookings
    )

    completed_count = sum(
        booking.get("status") == "completed"
        for booking in bookings
    )

    metric_cols = st.columns(4)

    metric_cols[0].metric("Total bookings", total)
    metric_cols[1].metric("Awaiting provider", pending_count)
    metric_cols[2].metric("Active rentals", active_count)
    metric_cols[3].metric("Completed", completed_count)

    st.divider()

    st.subheader(f"Booking records ({len(filtered)})")

    if not filtered:
        st.info("No bookings match the selected filters.")
        return

    for booking in filtered:

        booking_id = booking.get("id")
        status = booking.get("status", "unknown")

        status_label = STATUS_LABELS.get(
            status,
            status.replace("_", " ").title()
        )

        with st.expander(
            f"Booking #{booking_id} · {status_label} · "
            f"{booking.get('vehicle_name', 'Vehicle')}"
        ):

            left, right = st.columns(2)

            with left:
                st.markdown("**People and vehicle**")

                st.write(
                    "Customer:",
                    booking.get("customer_name") or "—"
                )

                st.write(
                    "Provider:",
                    booking.get("provider_name") or "—"
                )

                st.write(
                    "Vehicle:",
                    booking.get("vehicle_name") or "—"
                )

                st.write(
                    "Category:",
                    booking.get("vehicle_category")
                    or booking.get("requested_category")
                    or "—"
                )

                st.write(
                    "Vehicle location:",
                    booking.get("vehicle_location") or "—"
                )

            with right:
                st.markdown("**Rental and payment**")

                st.write(
                    "Pickup:",
                    _format_date(booking.get("pickup_date"))
                )

                st.write(
                    "Return:",
                    _format_date(booking.get("return_date"))
                )

                st.write(
                    "Rental days:",
                    booking.get("rental_days", "—")
                )

                st.write(
                    "Daily rate:",
                    _format_money(booking.get("daily_rate"))
                )

                st.write(
                    "Estimated total:",
                    _format_money(booking.get("total_price"))
                )

                payment_status = (
                    booking.get("payment_status") or "—"
                ).replace("_", " ").title()

                st.write("Payment status:", payment_status)

            st.markdown("**Emergency breakdown**")

            st.write(
                "Reported location:",
                booking.get("breakdown_location") or "—"
            )

            st.write(
                booking.get("breakdown_description")
                or "No description provided."
            )

            if booking.get("provider_note"):
                st.markdown("**Provider note**")
                st.write(booking["provider_note"])

            st.caption(
                f"Submitted: "
                f"{_format_datetime(booking.get('created_at'))}"
            )

    st.caption(
        "This page is read-only. Booking decisions and rental status "
        "changes remain in the provider workflow."
    )
