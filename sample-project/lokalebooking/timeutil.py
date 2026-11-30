"""Small helpers for dates and times.

All times in lokalebooking are local office time as naive datetimes.
"""

from collections.abc import Iterator
from datetime import date, datetime, timedelta

WEEKDAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def parse_datetime(text: str) -> datetime:
    """Parse "YYYY-MM-DD HH:MM" (or the ISO form with a T) as local office time."""
    try:
        value = datetime.fromisoformat(text.strip())
    except ValueError:
        raise ValueError(f'Expected "YYYY-MM-DD HH:MM", got "{text}"') from None
    if value.tzinfo is not None:
        raise ValueError(f'Use local office time without a time zone, got "{text}"')
    return value


def parse_week(text: str) -> date:
    """Parse an ISO week like "2026-W50" and return its Monday."""
    try:
        year, week = text.upper().split("-W")
        return date.fromisocalendar(int(year), int(week), 1)
    except ValueError:
        raise ValueError(f'Expected a week like "2026-W50", got "{text}"') from None


def week_start(day: date) -> date:
    return day - timedelta(days=day.weekday())


def iter_days(first: date, last: date) -> Iterator[date]:
    """Every day from first to last, both included."""
    day = first
    while day <= last:
        yield day
        day += timedelta(days=1)


def is_weekday(day: date) -> bool:
    return day.weekday() < 5
