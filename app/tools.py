import re


def get_booking_status(event_id: str, booking_id: str):
    """Mock booking API (as provided in the assignment)."""
    return f"Booking {booking_id} for {event_id} is confirmed."


_ID = re.compile(r"\b[A-Za-z]{1,4}-?\d{3,12}\b|\b\d{4,12}\b")


def extract_booking_id(text: str):
    m = _ID.search(text)
    return m.group(0) if m else None
