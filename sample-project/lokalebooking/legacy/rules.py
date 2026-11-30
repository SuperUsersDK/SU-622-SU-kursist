"""Booking rules from the old system."""

from datetime import datetime, time

OFFICE_OPENS = time(8, 0)
OFFICE_CLOSES = time(17, 0)


def is_within_office_hours(start: datetime, end: datetime) -> bool:
    return (
        start.weekday() < 5
        and start.date() == end.date()
        and OFFICE_OPENS <= start.time()
        and end.time() <= OFFICE_CLOSES
    )


def overlaps(a_start: datetime, a_end: datetime, b_start: datetime, b_end: datetime) -> bool:
    return a_start < b_end and b_start < a_end
