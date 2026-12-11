"""Import bookings from Facilities' Outlook export (semicolon-separated CSV).

Facilities exports the shared room calendars from Outlook once a year, when
the new year's recurring meetings are planned. The export uses Danish dates
(dd-mm-yyyy) and room names, not room ids.
"""

import csv
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from ..models import Booking
from ..storage import Storage
from .rules import is_within_office_hours, overlaps

COLUMNS = ["Subject", "Start Date", "Start Time", "End Date", "End Time", "Location", "Organizer", "Attendees"]


@dataclass
class ImportResult:
    imported: list[Booking] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)


def _parse(day: str, clock: str) -> datetime:
    return datetime.strptime(f"{day.strip()} {clock.strip()}", "%d-%m-%Y %H:%M")


def read_export(path: Path) -> list[dict[str, str]]:
    # Outlook writes a BOM, hence utf-8-sig
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{path.name} is missing columns: {', '.join(missing)}")
        # A short row gives None for the missing columns - treat them as empty, so the row is skipped, not a crash
        return [{key: value or "" for key, value in row.items() if key is not None} for row in reader]


def import_outlook_export(storage: Storage, path: Path, dry_run: bool = False) -> ImportResult:
    rooms_by_name = {room.name.lower(): room for room in storage.load_rooms()}
    bookings = storage.load_bookings()
    next_id = max((b.id for b in bookings), default=0) + 1
    result = ImportResult()

    for line_no, row in enumerate(read_export(path), start=2):
        room = rooms_by_name.get(row["Location"].strip().lower())
        if room is None:
            result.skipped.append(f"line {line_no}: unknown room {row['Location']!r}")
            continue
        try:
            start = _parse(row["Start Date"], row["Start Time"])
            end = _parse(row["End Date"], row["End Time"])
        except ValueError:
            result.skipped.append(f"line {line_no}: bad date or time")
            continue
        if not is_within_office_hours(start, end):
            result.skipped.append(f"line {line_no}: outside office hours")
            continue
        if any(b.room_id == room.id and overlaps(start, end, b.start, b.end) for b in bookings):
            result.skipped.append(f"line {line_no}: {room.name} is already booked")
            continue

        booking = Booking(
            id=next_id,
            room_id=room.id,
            title=row["Subject"].strip(),
            organizer=row["Organizer"].strip(),
            start=start,
            end=end,
            attendees=int(row["Attendees"] or 1),
            source="outlook-import",
        )
        next_id += 1
        bookings.append(booking)
        result.imported.append(booking)

    if result.imported and not dry_run:
        storage.save_bookings(bookings)
    return result
