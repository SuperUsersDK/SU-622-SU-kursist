"""Export bookings as an iCalendar (.ics) file that Outlook and Google Calendar can import.

Times are written as "floating" local times (no time zone), because
lokalebooking stores local office time without a zone. Only DTSTAMP (when the
file was made, required by RFC 5545) is in UTC.
"""

from datetime import UTC, datetime

from .directory import Directory
from .models import Booking, Room

PRODUCT_ID = "-//lokalebooking//EN"


def _escape(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )


def _fold(line: str) -> list[str]:
    """iCalendar lines must be at most 75 octets; longer lines continue with a space."""
    out = []
    while len(line.encode("utf-8")) > 75:
        cut = 75
        while len(line[:cut].encode("utf-8")) > 75:
            cut -= 1
        out.append(line[:cut])
        line = " " + line[cut:]
    out.append(line)
    return out


def _ics_time(value: datetime) -> str:
    return value.strftime("%Y%m%dT%H%M%S")


def booking_to_event(booking: Booking, room: Room | None, domain: str,
                     directory: Directory | None = None, stamp: datetime | None = None) -> list[str]:
    location = room.name if room else booking.room_id
    stamp = stamp or datetime.now(UTC)
    lines = [
        "BEGIN:VEVENT",
        f"UID:booking-{booking.id}@{domain}",
        f"DTSTAMP:{_ics_time(stamp.astimezone(UTC))}Z",
        f"DTSTART:{_ics_time(booking.start)}",
        f"DTEND:{_ics_time(booking.end)}",
        f"SUMMARY:{_escape(booking.title)}",
        f"LOCATION:{_escape(location)}",
        f"DESCRIPTION:{_escape(f'Organizer: {booking.organizer}, {booking.attendees} people')}",
    ]
    email = directory.email_of(booking.organizer) if directory else None
    if email:
        lines.append(f"ORGANIZER;CN={_escape(booking.organizer)}:mailto:{email}")
    lines.append("END:VEVENT")
    return lines


def to_ics(bookings: list[Booking], rooms: list[Room], domain: str,
           directory: Directory | None = None, stamp: datetime | None = None) -> str:
    rooms_by_id = {room.id: room for room in rooms}
    stamp = stamp or datetime.now(UTC)
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:{PRODUCT_ID}", "CALSCALE:GREGORIAN"]
    for booking in sorted(bookings, key=lambda b: b.start):
        lines.extend(booking_to_event(booking, rooms_by_id.get(booking.room_id), domain, directory, stamp))
    lines.append("END:VCALENDAR")

    folded = [part for line in lines for part in _fold(line)]
    return "\r\n".join(folded) + "\r\n"
