"""Reference tests for E08 (capacity and the 4-hour rule). Copy to tests/ in the project.

They use the `service` fixture from tests/conftest.py: room "small" has 4 seats, and "large" is booked
09:00-11:00 on Wednesday 9 December 2026. The matching code change is described in ../løsning.md.
"""

from datetime import datetime

import pytest

from lokalebooking.booking import BookingError


def book(service, start, end, attendees=2, room_id="small"):
    return service.create_booking(room_id=room_id, title="Meeting", organizer="Anna",
                                  start=datetime(2026, 12, 9, *start), end=datetime(2026, 12, 9, *end),
                                  attendees=attendees)


def test_room_can_be_filled_to_capacity(service):
    assert book(service, (13, 0), (14, 0), attendees=4).attendees == 4


def test_rejects_more_attendees_than_capacity(service):
    with pytest.raises(BookingError):
        book(service, (13, 0), (14, 0), attendees=5)


@pytest.mark.parametrize("end", [(9, 0), (12, 0)], ids=["1 hour", "exactly 4 hours"])
def test_allows_bookings_up_to_4_hours(service, end):
    book(service, (8, 0), end)


@pytest.mark.parametrize("end", [(12, 1), (16, 0)], ids=["4 hours 1 minute", "8 hours"])
def test_rejects_bookings_longer_than_4_hours(service, end):
    with pytest.raises(BookingError):
        book(service, (8, 0), end)
