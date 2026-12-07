# Architecture

lokalebooking is a command-line tool used by about 60 people at the office and by Facilities.

```
cli.py              argparse, printing – no business rules
booking.py          BookingService: rooms, bookings and the booking rules
models.py           dataclasses: Room, Booking, Person, MenuItem, CateringOrder
catering.py         catering orders for bookings (menu, orders, prices)
storage.py          JSON files in data/ (rooms, bookings, people, menu, catering orders)
directory.py        staff directory: organizer -> department and email
reports.py          utilization reports for Facilities
calendar_export.py  iCalendar (.ics) export
notifications.py    builds the request for the calendar integration
config.py           settings from environment variables
timeutil.py         date and week helpers
formatting.py       tables and text for the CLI
legacy/             the importer for Facilities' Outlook export (from the old system)
```

## Data

Everything is stored as JSON in `data/`. The files are small (a few hundred bookings a year), so we read and write
the whole file each time. `Storage` writes through a temporary file, so a crash never leaves half a file.

We discussed moving to SQLite in 2024 (see `decisions/0001-json-storage.md`) and decided against it for now.

## Times

All times are local office time. See `timeutil.py`.

## Calendar integration

`notifications.py` only builds the request; the integration itself runs in another system. It needs
`CALENDAR_API_KEY`, which is read from the environment or from `.env`.
