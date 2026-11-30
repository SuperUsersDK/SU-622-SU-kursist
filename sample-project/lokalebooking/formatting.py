"""Text output for the CLI."""

from .models import Booking, Room
from .timeutil import WEEKDAY_NAMES


def render_table(headers: list[str], rows: list[list[str]], align_right: set[int] | None = None) -> str:
    """Render rows as a plain-text table with a header line."""
    align_right = align_right or set()
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    def line(cells: list[str]) -> str:
        parts = [
            cell.rjust(widths[i]) if i in align_right else cell.ljust(widths[i])
            for i, cell in enumerate(cells)
        ]
        return "  ".join(parts).rstrip()

    out = [line(headers), line(["-" * w for w in widths])]
    out.extend(line(row) for row in rows)
    return "\n".join(out)


def format_slot(booking: Booking) -> str:
    day = WEEKDAY_NAMES[booking.start.weekday()]
    return f"{day} {booking.start:%Y-%m-%d %H:%M}-{booking.end:%H:%M}"


def format_room(room: Room) -> str:
    equipment = ", ".join(room.equipment) or "-"
    return f"{room.id:<14} {room.name:<14} {room.capacity:>3} seats  {equipment}"


def format_percent(value: float) -> str:
    return f"{value * 100:.0f}%"
