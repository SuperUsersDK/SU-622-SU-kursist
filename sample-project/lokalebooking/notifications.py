"""Calendar notifications for new and cancelled bookings.

The calendar integration itself is not part of this project. We only build
the request that would be sent, so the CLI can show it.
"""

import os

from .config import load_settings
from .models import Booking


def load_api_key() -> str | None:
    key = os.environ.get("CALENDAR_API_KEY")
    if key:
        return key
    env_file = load_settings().env_file
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "CALENDAR_API_KEY":
                return value.strip()
    return None


class NotificationError(Exception):
    """Raised when a notification cannot be built."""


def _require_key() -> str:
    key = load_api_key()
    if not key:
        raise NotificationError("CALENDAR_API_KEY is not configured, so no notification was sent")
    return key


def build_notification(booking: Booking) -> str:
    key = _require_key()
    return (
        f"POST /calendar/events room={booking.room_id} "
        f"start={booking.start.isoformat(timespec='minutes')} "
        f"end={booking.end.isoformat(timespec='minutes')} "
        f"(api key ...{key[-4:]})"
    )


def build_cancellation(booking: Booking) -> str:
    key = _require_key()
    return f"DELETE /calendar/events/booking-{booking.id} (api key ...{key[-4:]})"
