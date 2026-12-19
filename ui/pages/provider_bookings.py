
# ui/pages/provider_bookings.py

import streamlit as st

from auth.permissions import require_login
from auth.session import current_user
from services.booking_service import BookingService


STATUS_LABELS = {
    "pending_provider": "Awaiting your decision",
    "provider_confirmed": "Confirmed",
    "rejected": "Rejected",
    "active": "Rental in progress",
    "completed": "Completed",
    "cancelled": "Cancelled",
}


def _money(value):
    try:
        return f"PKR {float(value):,.2f}"
    except (TypeError, ValueError):
        return "Price unavailable"


def _date(value):
    return value.strftime("%d %b %Y") if hasattr(value, "strftime") else str(value)


def _show_booking(booking):
    booking_id = booking["id"]
    status = booking.get("status", "unknown")

    st.subheader(
        f"Booking #{booking_id} — "
        f"{STATUS_LABELS.get(status, status.replace('_', ' ').title())}"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Customer:**", booking.get("customer_name", "Customer"))
        st.write("**Vehicle:**", booking.get("vehicle_name", "Vehicle"))
        st.write("**Category:**", booking.get("requested_category", "—"))
        st.write("**Pickup:**", _date(booking.get("pickup_date")))
        st.write("**Return:**", _date(booking.get("return_date")))

    with col2:
        st.write("**Breakdown location:**", booking.get("breakdown_location", "—"))
        st.write("**Daily rate:**", _money(booking.get("daily_rate_snapshot")))
        st.write("**Rental days:**", booking.get("rental_days", "—"))
        st.write("**Estimated total:**", _money(booking.get("total_price")))
        st.write("**Submitted:**", _date(booking.get("created_at")))

    st.write("**Breakdown description**")
    st.write(booking.get("breakdown_description") or "No description provided.")

    if booking.get("provider_note"):
        st.info(f"Your previous note: {booking['provider_note']}")

    note = st.text_area(
        "Provider note (optional)",
        key=f"provider_note_{booking_id}",
        placeholder="Explain your decision or provide instructions to the customer.",
        max_chars=1000,
    )

    if status == "pending_provider":
        accept_col, reject_col = st.columns(2)

        with accept_col:
            if st.button(
                "Accept request",
                key=f"accept_{booking_id}",
                type="primary",
                use_container_width=True,
            ):
                try:
                    BookingService.provider_decision(
                        user=current_user(),
                        booking_id=booking_id,
                        decision="accept",
                        provider_note=note.strip() or None,
                    )
                    st.success("Booking accepted.")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))

        with reject_col:
            if st.button(
                "Reject request",
                key=f"reject_{booking_id}",
                use_container_width=True,
            ):
                try:
                    BookingService.provider_decision(
                        user=current_user(),
                        booking_id=booking_id,
                        decision="reject",
                        provider_note=note.strip() or None,
                    )
                    st.success("Booking rejected.")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))

    elif status == "provider_confirmed":
        if st.button(
            "Start rental",
            key=f"start_{booking_id}",
            type="primary",
        ):
            try:
                BookingService.update_rental_status(
                    user=current_user(),
                    booking_id=booking_id,
                    new_status="active",
                )
                st.success("Rental started.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

    elif status == "active":
        if st.button(
            "Mark rental as completed",
            key=f"complete_{booking_id}",
            type="primary",
        ):
            try:
                BookingService.update_rental_status(
                    user=current_user(),
                    booking_id=booking_id,
                    new_status="completed",
                )
                st.success("Rental marked as completed.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))


def render():
    require_login()
    user = current_user()

    if not user or getattr(user, "role", None) != "provider":
        st.error("Access denied. This page is only available to vehicle providers.")
        st.stop()

    st.title("Booking Requests")
    st.caption(
        "Review emergency replacement requests and manage your confirmed rentals."
    )

    try:
        bookings = BookingService.provider_bookings(user)
    except Exception as exc:
        st.error(f"Could not load your bookings: {exc}")
        return

    if not bookings:
        st.info("You don't have any booking requests or rentals yet.")
        return

    pending = [
        b for b in bookings
        if b.get("status") == "pending_provider"
    ]
    confirmed = [
        b for b in bookings
        if b.get("status") == "provider_confirmed"
    ]
    active = [
        b for b in bookings
        if b.get("status") == "active"
    ]
    history = [
        b for b in bookings
        if b.get("status") in {"rejected", "completed", "cancelled"}
    ]

    metric_cols = st.columns(4)
    metric_cols[0].metric("New requests", len(pending))
    metric_cols[1].metric("Confirmed", len(confirmed))
    metric_cols[2].metric("Active rentals", len(active))
    metric_cols[3].metric("History", len(history))

    st.divider()

    sections = [
        ("Incoming requests", pending),
        ("Confirmed bookings", confirmed),
        ("Active rentals", active),
        ("Booking history", history),
    ]

    for heading, section_bookings in sections:
        with st.expander(f"{heading} ({len(section_bookings)})", expanded=bool(section_bookings and heading == "Incoming requests")):
            if not section_bookings:
                st.caption("Nothing to display in this section.")
                continue

            for booking in section_bookings:
                with st.container(border=True):
                    _show_booking(booking)
