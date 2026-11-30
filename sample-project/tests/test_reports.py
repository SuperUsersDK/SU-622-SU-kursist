from datetime import date, datetime

from lokalebooking.reports import (
    minutes_by_department,
    open_minutes_per_day,
    oversized_bookings,
    room_utilization,
)

WEEK = (date(2026, 12, 7), date(2026, 12, 13))


def test_open_minutes_per_day():
    assert open_minutes_per_day() == 11 * 60


def test_utilization_counts_weekdays_only(service):
    report = {r.room_id: r for r in room_utilization(service, *WEEK)}

    assert report["large"].available_minutes == 5 * 11 * 60
    assert report["large"].booked_minutes == 120
    assert report["large"].bookings == 1
    assert report["small"].utilization == 0


def test_most_used_room_first(service):
    assert [r.room_id for r in room_utilization(service, *WEEK)] == ["large", "small"]


def test_minutes_by_department(service, directory):
    service.create_booking("small", "1:1", "Anna Berg",
                           datetime(2026, 12, 10, 9, 0), datetime(2026, 12, 10, 9, 30), 2)

    totals = minutes_by_department(service.list_bookings(), directory)

    assert totals == {"HR": 120, "Development": 30}


def test_oversized_bookings(service):
    service.create_booking("large", "1:1", "Mette",
                           datetime(2026, 12, 10, 9, 0), datetime(2026, 12, 10, 9, 30), 2)

    assert [b.title for b in oversized_bookings(service, service.list_bookings())] == ["1:1"]
