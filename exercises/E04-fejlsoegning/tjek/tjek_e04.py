"""E04 check: is support case #4711 really fixed? Independent of how you prompted the agent.

Run from your project folder (the one with the `lokalebooking` folder), with the same Python you use for the project:

    python "<kursusmappe>\\exercises\\E04-fejlsoegning\\tjek\\tjek_e04.py"

It checks the behaviour of BookingService.create_booking() in a throwaway data folder, so your own data/ is never
touched. Exit code 0 means every overlap case behaves correctly. The "Husk" lines at the end are advice, not pass/fail.
"""

import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.getcwd())

try:
    from lokalebooking.booking import BookingError, BookingService
    from lokalebooking.storage import Storage
except ImportError:
    sys.exit("Kan ikke finde lokalebooking. Kør tjekket fra projektmappen (cd $HOME\\lokalebooking).")

ROOMS = [
    {"id": "kronborg", "name": "Kronborg", "capacity": 12, "equipment": ["screen"], "building": "main", "floor": 2},
    {"id": "rosenborg", "name": "Rosenborg", "capacity": 12, "equipment": [], "building": "main", "floor": 1},
]
# Same situation as support case #4711: Kronborg is booked 09:00-11:00 on Wednesday 9 December 2026.
EXISTING = {"id": 1, "room_id": "kronborg", "title": "Customer workshop", "organizer": "Sales",
            "start": "2026-12-09T09:00", "end": "2026-12-09T11:00", "attendees": 6, "source": "cli"}

# (description, room, start, end, should the booking be accepted?)
CASES = [
    ("starter før og slutter inden i (08:30-10:00) - selve sag #4711", "kronborg", (8, 30), (10, 0), False),
    ("omslutter helt (08:00-12:00)", "kronborg", (8, 0), (12, 0), False),
    ("ligger helt inden i (09:30-10:30)", "kronborg", (9, 30), (10, 30), False),
    ("starter inden i og slutter efter (10:00-12:00)", "kronborg", (10, 0), (12, 0), False),
    ("præcis samme tid (09:00-11:00)", "kronborg", (9, 0), (11, 0), False),
    ("rører kun forfra (08:00-09:00) - skal være tilladt", "kronborg", (8, 0), (9, 0), True),
    ("rører kun bagfra (11:00-12:00) - skal være tilladt", "kronborg", (11, 0), (12, 0), True),
    ("samme tid i et andet lokale - skal være tilladt", "rosenborg", (9, 0), (11, 0), True),
]


def attempt(room: str, start: tuple[int, int], end: tuple[int, int]) -> bool:
    """True if the booking is accepted. Every case gets its own fresh data folder."""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "rooms.json").write_text(json.dumps(ROOMS), encoding="utf-8")
        (folder / "bookings.json").write_text(json.dumps([EXISTING]), encoding="utf-8")
        (folder / "people.json").write_text("[]", encoding="utf-8")
        service = BookingService(Storage(folder))
        try:
            service.create_booking(room_id=room, title="Check", organizer="Check",
                                   start=datetime(2026, 12, 9, *start), end=datetime(2026, 12, 9, *end), attendees=3)
        except BookingError:
            return False
        return True


def git(*args: str) -> str | None:
    try:
        done = subprocess.run(["git", *args], capture_output=True, encoding="utf-8", errors="replace")
    except OSError:
        return None
    return done.stdout.strip() if done.returncode == 0 else None


failed = 0
print("Sag #4711 - overlap i BookingService.create_booking()\n")
for description, room, start, end, should_accept in CASES:
    accepted = attempt(room, start, end)
    ok = accepted == should_accept
    failed += not ok
    expected = "accepteres" if should_accept else "afvises"
    print(f"  {'OK  ' if ok else 'FEJL'} {description}" + ("" if ok else f"  -> skulle {expected}"))

print()
if failed:
    print(f"{failed} af {len(CASES)} tilfælde opfører sig forkert. Fejlen er ikke rettet (endnu) - eller rettelsen er for bred/smal.")
else:
    print(f"Alle {len(CASES)} tilfælde opfører sig rigtigt. Sagen er løst.")

# Advice about the way you worked. Not pass/fail - these are the habits E04 trains.
if git("rev-parse", "--verify", "--quiet", "start"):
    print("\nHusk:")
    stat = git("diff", "--numstat", "start", "--", "tests") or ""
    removed = sum(int(line.split("\t")[1]) for line in stat.splitlines() if line.split("\t")[1].isdigit())
    added = sum(int(line.split("\t")[0]) for line in stat.splitlines() if line.split("\t")[0].isdigit())
    print(f"  {'OK  ' if added else 'HUSK'} regressionstest: {added} linjer er tilføjet i tests/"
          + ("" if added else " - tilføj en test, der fejlede før rettelsen"))
    print(f"  {'OK  ' if not removed else 'HUSK'} eksisterende tests er {'urørte' if not removed else f'ændret: {removed} linjer fjernet'}"
          + ("" if not removed else " - ret koden, ikke testene"))
    print(f"  {'OK  ' if git('log', '--grep=4711', '--oneline', 'start..HEAD') else 'HUSK'} en commit nævner #4711")
    print(f"  {'OK  ' if not git('status', '--porcelain') else 'HUSK'} arbejdstræet er committet")

sys.exit(1 if failed else 0)
