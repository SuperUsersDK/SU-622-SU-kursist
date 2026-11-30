from datetime import date, datetime, time

from .models import Booking, Room
from .storage import Storage

OPENING_TIME = time(7, 0)
CLOSING_TIME = time(18, 0)


class BookingError(Exception):
    """Raised when a booking request is rejected."""


class BookingService:
    def __init__(self, storage: Storage):
        self.storage = storage

    def list_rooms(self, building: str | None = None) -> list[Room]:
        rooms = self.storage.load_rooms()
        if building:
            rooms = [r for r in rooms if r.building == building]
        return sorted(rooms, key=lambda r: r.name)

    def get_room(self, room_id: str) -> Room:
        for room in self.storage.load_rooms():
            if room.id == room_id:
                return room
        raise BookingError(f"Unknown room: {room_id}")

    def get_booking(self, booking_id: int) -> Booking:
        for booking in self.storage.load_bookings():
            if booking.id == booking_id:
                return booking
        raise BookingError(f"No booking with id {booking_id}")

    def list_bookings(
        self,
        room_id: str | None = None,
        day: date | None = None,
        organizer: str | None = None,
    ) -> list[Booking]:
        bookings = self.storage.load_bookings()
        if room_id:
            bookings = [b for b in bookings if b.room_id == room_id]
        if day:
            bookings = [b for b in bookings if b.start.date() == day]
        if organizer:
            bookings = [b for b in bookings if b.organizer.lower() == organizer.lower()]
        return sorted(bookings, key=lambda b: b.start)

    def bookings_between(self, first: date, last: date) -> list[Booking]:
        """Bookings that start on a day from first to last, both included."""
        return [
            b for b in self.list_bookings() if first <= b.start.date() <= last
        ]

    def conflicts(
        self,
        room_id: str,
        start: datetime,
        end: datetime,
        bookings: list[Booking] | None = None,
    ) -> list[Booking]:
        if bookings is None:
            bookings = self.storage.load_bookings()
        return [
            b for b in bookings if b.room_id == room_id and b.start <= start < b.end
        ]

    def create_booking(
        self,
        room_id: str,
        title: str,
        organizer: str,
        start: datetime,
        end: datetime,
        attendees: int,
    ) -> Booking:
        room = self.get_room(room_id)

        if end <= start:
            raise BookingError("End time must be after start time")
        if start.date() != end.date():
            raise BookingError("A booking cannot span several days")
        if start.weekday() >= 5 or start.time() < OPENING_TIME or end.time() > CLOSING_TIME:
            raise BookingError("Rooms can only be booked on weekdays between 07:00 and 18:00")
        if attendees < 1:
            raise BookingError("A booking needs at least one attendee")
        if attendees >= room.capacity:
            raise BookingError(f"{room.name} has room for {room.capacity} people")

        bookings = self.storage.load_bookings()
        clashes = self.conflicts(room_id, start, end, bookings)
        if clashes:
            taken = ", ".join(
                f"{b.start:%H:%M}-{b.end:%H:%M} ({b.title})" for b in clashes
            )
            raise BookingError(f"{room.name} is already booked: {taken}")

        booking = Booking(
            id=max((b.id for b in bookings), default=0) + 1,
            room_id=room_id,
            title=title,
            organizer=organizer,
            start=start,
            end=end,
            attendees=attendees,
        )
        bookings.append(booking)
        self.storage.save_bookings(bookings)
        return booking

    def cancel_booking(self, booking_id: int) -> Booking:
        bookings = self.storage.load_bookings()
        remaining = [b for b in bookings if b.id != booking_id]
        if len(remaining) == len(bookings):
            raise BookingError(f"No booking with id {booking_id}")
        self.storage.save_bookings(remaining)
        return next(b for b in bookings if b.id == booking_id)
