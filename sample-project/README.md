# lokalebooking

A command-line tool for booking the office meeting rooms. Facilities also uses it for utilization reports and for
importing their yearly Outlook export.

## Requirements

- Python 3.12 or newer
- pytest (only for running the tests), listed in `requirements-dev.txt`

The tool itself uses only the standard library. To run the tests, install pytest in a virtual environment.
Python from Homebrew and many Linux distributions refuses a global `pip install` ("externally-managed-environment").

bash (macOS, Linux):
```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

PowerShell (Windows):
```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

Activate the environment again in each new terminal. If pytest is already installed for your Python, you can skip
the virtual environment.

## Usage

Run the commands from this folder:

```
python -m lokalebooking rooms
python -m lokalebooking rooms --building annex
python -m lokalebooking bookings --date 2026-12-09
python -m lokalebooking bookings --room kronborg
python -m lokalebooking book --room kronborg --title "Team meeting" --organizer Anna --start "2026-12-09 13:00" --end "2026-12-09 14:00" --attendees 6
python -m lokalebooking cancel 9
python -m lokalebooking report --week 2026-W50
python -m lokalebooking report --week 2026-W50 --by-department
python -m lokalebooking export --room kronborg --out kronborg.ics
python -m lokalebooking import-outlook data/import/outlook-export-2027.csv --dry-run
python -m lokalebooking people
```

Rooms, bookings and the staff directory are stored in `data/`. Set `LOKALEBOOKING_DATA_DIR` to use another folder.

`book --notify` and `cancel --notify` show the request for the calendar integration. It needs `CALENDAR_API_KEY`,
from the environment or from `.env`.

## Tests

```
python -m pytest
```

## More

- `docs/architecture.md` – modules and data
- `docs/decisions/` – architecture decisions
