from datetime import date, datetime

import pytest

from lokalebooking.booking import BookingError


def test_list_rooms_sorted_by_name(service):
    assert [r.name for r in service.list_rooms()] == ["Large", "Small"]


def test_create_booking(service):
    booking = service.create_booking(
        room_id="small",
        title="Stand-up",
        organizer="Anna",
        start=datetime(2026, 12, 9, 9, 0),
        end=datetime(2026, 12, 9, 9, 15),
        attendees=3,
    )

    assert booking.id == 2
    assert len(service.list_bookings(room_id="small")) == 1


def test_booking_is_saved(service, storage):
    service.create_booking(
        room_id="large",
        title="Review",
        organizer="Sofie",
        start=datetime(2026, 12, 9, 13, 0),
        end=datetime(2026, 12, 9, 14, 0),
        attendees=5,
    )

    assert [b.title for b in storage.load_bookings()] == ["Planning", "Review"]


def test_rejects_same_start_time(service):
    with pytest.raises(BookingError):
        service.create_booking(
            room_id="large",
            title="Clash",
            organizer="Lars",
            start=datetime(2026, 12, 9, 9, 0),
            end=datetime(2026, 12, 9, 10, 0),
            attendees=4,
        )


def test_rejects_end_before_start(service):
    with pytest.raises(BookingError):
        service.create_booking(
            room_id="small",
            title="Backwards",
            organizer="Lars",
            start=datetime(2026, 12, 9, 10, 0),
            end=datetime(2026, 12, 9, 9, 0),
            attendees=2,
        )


def test_list_bookings_for_day(service):
    assert len(service.list_bookings(day=date(2026, 12, 9))) == 1
    assert service.list_bookings(day=date(2026, 12, 10)) == []


def test_cancel_booking(service):
    service.cancel_booking(1)

    assert service.list_bookings() == []


def test_cancel_unknown_booking(service):
    with pytest.raises(BookingError):
        service.cancel_booking(99)
