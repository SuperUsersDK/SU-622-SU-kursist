"""Utilization reports for Facilities.

Utilization is booked time divided by the time a room can be booked: the
opening hours on weekdays. Weekends do not count.
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime

from .booking import CLOSING_TIME, OPENING_TIME, BookingService
from .directory import Directory
from .models import Booking
from .timeutil import is_weekday, iter_days


@dataclass
class RoomUtilization:
    room_id: str
    room_name: str
    booked_minutes: int
    available_minutes: int
    bookings: int

    @property
    def utilization(self) -> float:
        if not self.available_minutes:
            return 0.0
        return self.booked_minutes / self.available_minutes


def open_minutes_per_day() -> int:
    opening = datetime.combine(date.min, OPENING_TIME)
    closing = datetime.combine(date.min, CLOSING_TIME)
    return int((closing - opening).total_seconds() // 60)


def room_utilization(service: BookingService, first: date, last: date) -> list[RoomUtilization]:
    weekdays = sum(1 for day in iter_days(first, last) if is_weekday(day))
    available = weekdays * open_minutes_per_day()
    bookings = service.bookings_between(first, last)

    report = []
    for room in service.list_rooms():
        mine = [b for b in bookings if b.room_id == room.id]
        report.append(
            RoomUtilization(
                room_id=room.id,
                room_name=room.name,
                booked_minutes=sum(b.duration_minutes for b in mine),
                available_minutes=available,
                bookings=len(mine),
            )
        )
    return sorted(report, key=lambda r: r.utilization, reverse=True)


def minutes_by_department(bookings: list[Booking], directory: Directory) -> dict[str, int]:
    totals: dict[str, int] = defaultdict(int)
    for booking in bookings:
        totals[directory.department_of(booking.organizer)] += booking.duration_minutes
    return dict(sorted(totals.items(), key=lambda item: item[1], reverse=True))


def oversized_bookings(service: BookingService, bookings: list[Booking], ratio: float = 0.4) -> list[Booking]:
    """Bookings that use less than `ratio` of the room's seats.

    Facilities uses this list to ask people to pick a smaller room.
    """
    rooms = {room.id: room for room in service.list_rooms()}
    return [
        b for b in bookings
        if b.room_id in rooms and b.attendees < rooms[b.room_id].capacity * ratio
    ]
