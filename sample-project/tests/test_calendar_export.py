from datetime import UTC, datetime

from lokalebooking.calendar_export import _escape, _fold, to_ics
from lokalebooking.models import Booking, Room

ROOM = Room(id="large", name="Large", capacity=12)


def make_booking(title="Planning"):
    return Booking(id=1, room_id="large", title=title, organizer="Mette",
                   start=datetime(2026, 12, 9, 9, 0), end=datetime(2026, 12, 9, 11, 0), attendees=6)


def test_event_has_floating_local_times():
    ics = to_ics([make_booking()], [ROOM], "example.invalid")

    assert "DTSTART:20261209T090000\r\n" in ics
    assert "DTEND:20261209T110000\r\n" in ics
    assert "UID:booking-1@example.invalid" in ics


def test_event_has_a_utc_timestamp():
    stamp = datetime(2026, 11, 24, 8, 30, tzinfo=UTC)
    ics = to_ics([make_booking()], [ROOM], "example.invalid", stamp=stamp)

    assert "DTSTAMP:20261124T083000Z\r\n" in ics


def test_lines_end_with_crlf():
    ics = to_ics([make_booking()], [ROOM], "example.invalid")

    assert ics.startswith("BEGIN:VCALENDAR\r\n")
    assert ics.endswith("END:VCALENDAR\r\n")


def test_organizer_email_from_directory(directory):
    ics = to_ics([make_booking()], [ROOM], "example.invalid", directory)

    assert "ORGANIZER;CN=Mette:mailto:mh@example.invalid" in ics


def test_special_characters_are_escaped():
    assert _escape("Review; part 1, draft") == "Review\\; part 1\\, draft"


def test_long_lines_are_folded():
    parts = _fold("SUMMARY:" + "x" * 100)

    assert len(parts) == 2
    assert parts[1].startswith(" ")
    assert all(len(p.encode("utf-8")) <= 75 for p in parts)
