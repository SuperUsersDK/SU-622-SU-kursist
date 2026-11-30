"""Coffee, breakfast and lunch for meetings.

The canteen needs orders by 12:00 on the last weekday before the meeting.
Orders are invoiced to the organizer's department once a month.
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from .booking import BookingService
from .directory import Directory
from .models import CateringOrder, MenuItem
from .storage import Storage

ORDER_DEADLINE = time(12, 0)


class CateringError(Exception):
    """Raised when a catering order is rejected."""


@dataclass
class InvoiceLine:
    department: str
    item_name: str
    quantity: int
    amount_ore: int


def order_deadline(meeting_day: date) -> datetime:
    """12:00 on the last weekday before the meeting."""
    day = meeting_day - timedelta(days=1)
    while day.weekday() >= 5:
        day -= timedelta(days=1)
    return datetime.combine(day, ORDER_DEADLINE)


def format_kroner(amount_ore: int) -> str:
    kroner, ore = divmod(amount_ore, 100)
    return f"{kroner:,}".replace(",", ".") + f",{ore:02d} kr."


class CateringService:
    def __init__(self, storage: Storage, bookings: BookingService):
        self.storage = storage
        self.bookings = bookings

    def menu(self) -> list[MenuItem]:
        return self.storage.load_menu()

    def _item(self, item_id: str) -> MenuItem:
        for item in self.menu():
            if item.id == item_id:
                return item
        raise CateringError(f"Unknown menu item: {item_id}")

    def orders_for(self, booking_id: int) -> list[CateringOrder]:
        return [o for o in self.storage.load_orders() if o.booking_id == booking_id]

    def place_order(self, booking_id: int, item_id: str, quantity: int,
                    now: datetime | None = None) -> CateringOrder:
        now = now or datetime.now()
        booking = self.bookings.get_booking(booking_id)
        self._item(item_id)

        if quantity < 1:
            raise CateringError("Order at least one")
        if quantity > booking.attendees:
            raise CateringError(f"The booking is for {booking.attendees} people")
        deadline = order_deadline(booking.start.date())
        if now > deadline:
            raise CateringError(f"Too late: orders for {booking.start:%Y-%m-%d} closed {deadline:%Y-%m-%d %H:%M}")

        orders = self.storage.load_orders()
        order = CateringOrder(
            id=max((o.id for o in orders), default=0) + 1,
            booking_id=booking_id,
            item_id=item_id,
            quantity=quantity,
        )
        orders.append(order)
        self.storage.save_orders(orders)
        return order

    def cancel_for_booking(self, booking_id: int) -> int:
        """Remove all orders for a booking. Returns how many were removed."""
        orders = self.storage.load_orders()
        remaining = [o for o in orders if o.booking_id != booking_id]
        if len(remaining) != len(orders):
            self.storage.save_orders(remaining)
        return len(orders) - len(remaining)

    def invoice(self, year: int, month: int, directory: Directory) -> list[InvoiceLine]:
        prices = {item.id: item for item in self.menu()}
        bookings = {b.id: b for b in self.bookings.list_bookings()}
        totals: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])

        for order in self.storage.load_orders():
            booking = bookings.get(order.booking_id)
            if booking is None or (booking.start.year, booking.start.month) != (year, month):
                continue
            item = prices.get(order.item_id)
            if item is None:
                raise CateringError(f"Order #{order.id} refers to {order.item_id}, which is not on the menu")
            key = (directory.department_of(booking.organizer), item.name)
            totals[key][0] += order.quantity
            totals[key][1] += order.quantity * item.price_ore

        return [
            InvoiceLine(department, item_name, quantity, amount)
            for (department, item_name), (quantity, amount) in sorted(totals.items())
        ]
