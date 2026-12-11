"""E08 check: does the code follow the rules, and do YOUR tests catch it when it doesn't?

Run from your project folder (the one with the `lokalebooking` folder), with the project's Python (the one with pytest):

    python "<kursusmappe>\\exercises\\E08-test-foerst\\tjek\\tjek_e08.py"

Part 1 checks the behaviour of create_booking() in a throwaway data folder.
Part 2 is a mutation check: it copies your project to a temporary folder, plants one known bug at a time in the copy
and runs your tests. A good test suite turns red for every planted bug. Your own project is never changed.
Exit code 0 means both parts are fine.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
PROJECT = Path.cwd()
sys.path.insert(0, str(PROJECT))

if not (PROJECT / "lokalebooking").is_dir():
    sys.exit("Kan ikke finde lokalebooking. Kør tjekket fra projektmappen (cd $HOME\\lokalebooking).")
try:
    from lokalebooking.booking import BookingError, BookingService
    from lokalebooking.storage import Storage
except Exception as error:  # noqa: BLE001 - a half-made change must give a message, not a traceback
    sys.exit(f"lokalebooking kan ikke importeres: {type(error).__name__}: {error}\n"
             "Kør `python -m pytest` for at se, hvor fejlen er, ret den, og kør tjekket igen.")
if subprocess.run([sys.executable, "-c", "import pytest"], capture_output=True, check=False).returncode != 0:
    sys.exit("pytest mangler i denne Python. Aktivér projektets .venv (se E01), og kør tjekket igen.")

# --- Part 1: behaviour -------------------------------------------------------------------------------------------

ROOMS = [{"id": "small", "name": "Small", "capacity": 4, "equipment": [], "building": "main", "floor": 1}]

# (description, start, end, attendees, should the booking be accepted?)
CASES = [
    ("lokale med 4 pladser: 4 personer accepteres", (9, 0), (10, 0), 4, True),
    ("lokale med 4 pladser: 5 personer afvises", (9, 0), (10, 0), 5, False),
    ("præcis 4 timer (08:00-12:00) accepteres", (8, 0), (12, 0), 2, True),
    ("4 timer og 1 minut (08:00-12:01) afvises", (8, 0), (12, 1), 2, False),
    ("en almindelig booking (13:00-14:00) accepteres", (13, 0), (14, 0), 2, True),
]


def attempt(start: tuple[int, int], end: tuple[int, int], attendees: int) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "rooms.json").write_text(json.dumps(ROOMS), encoding="utf-8")
        (folder / "bookings.json").write_text("[]", encoding="utf-8")
        (folder / "people.json").write_text("[]", encoding="utf-8")
        try:
            BookingService(Storage(folder)).create_booking(
                room_id="small", title="Check", organizer="Check",
                start=datetime(2026, 12, 9, *start), end=datetime(2026, 12, 9, *end), attendees=attendees)
        except BookingError:
            return False
        except Exception as error:  # noqa: BLE001 - e.g. a changed signature: say so instead of a traceback
            sys.exit(f"create_booking fejlede uventet: {type(error).__name__}: {error}\n"
                     "En booking skal enten lykkes eller give BookingError. Kør `python -m pytest`.")
        return True


# --- Part 2: mutants ---------------------------------------------------------------------------------------------
# Each mutant wraps create_booking() in the copy, so it works however the rules were written. `original` is the
# participant's own create_booking(); `restore` changes a saved booking back after calling it with milder values.

MUTANT_FRAME = '''

# --- planted by tjek_e08.py in a temporary copy - never in your project ---
def _e08_plant_mutant():
    from datetime import timedelta
    original = BookingService.create_booking

    def restore(self, booking, **changes):
        bookings = self.storage.load_bookings()
        for saved in bookings:
            if saved.id == booking.id:
                for name, value in changes.items():
                    setattr(saved, name, value)
        self.storage.save_bookings(bookings)
        for name, value in changes.items():
            setattr(booking, name, value)
        return booking

    def create_booking(self, room_id, title, organizer, start, end, attendees):
{body}
        return original(self, room_id, title, organizer, start, end, attendees)

    BookingService.create_booking = create_booking


_e08_plant_mutant()
'''

# (what the bug is, what a test that catches it does, body)
MUTANTS = [
    ("et fuldt lokale afvises (>= i stedet for >)",
     "book præcis så mange personer, som lokalet har plads til",
     """        room = self.get_room(room_id)
        if attendees >= room.capacity:
            raise BookingError(f"{room.name} has room for {room.capacity} people")"""),
    ("én person for meget accepteres",
     "book én person mere, end lokalet har plads til",
     """        room = self.get_room(room_id)
        if attendees == room.capacity + 1:
            return restore(self, original(self, room_id, title, organizer, start, end, room.capacity),
                           attendees=attendees)"""),
    ("præcis 4 timer afvises",
     "book præcis 4 timer (fx 08:00-12:00) og forvent, at det lykkes",
     """        if end - start >= timedelta(hours=4):
            raise BookingError("A booking can last at most 4 hours")"""),
    ("4 timer og 1 minut accepteres",
     "book 4 timer og 1 minut (fx 08:00-12:01) og forvent BookingError",
     """        if timedelta(hours=4) < end - start <= timedelta(hours=4, minutes=1):
            return restore(self, original(self, room_id, title, organizer, start, start + timedelta(hours=4),
                                          attendees), end=end)"""),
    ("4-timers-reglen mangler helt",
     "book mere end 4 timer og forvent BookingError",
     """        if end - start > timedelta(hours=4):
            return restore(self, original(self, room_id, title, organizer, start, start + timedelta(hours=4),
                                          attendees), end=end)"""),
]

CHILD_ENV = {k: v for k, v in os.environ.items() if k not in ("LOKALEBOOKING_DATA_DIR", "CALENDAR_API_KEY")}
CHILD_ENV["PYTHONUTF8"] = "1"


def tests_pass(copy: Path) -> bool:
    done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"], cwd=copy,
                          capture_output=True, encoding="utf-8", errors="replace", env=CHILD_ENV, check=False)
    return done.returncode == 0


failed = 0
print("Del 1 - koden følger reglerne\n")
for description, start, end, attendees, should_accept in CASES:
    ok = attempt(start, end, attendees) == should_accept
    failed += not ok
    print(f"  {'OK  ' if ok else 'FEJL'} {description}")

print("\nDel 2 - dine tests fanger fejl (mutationstjek)\n")
with tempfile.TemporaryDirectory() as tmp:
    copy = Path(shutil.copytree(PROJECT, Path(tmp) / "kopi",
                                ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache")))
    booking_py = copy / "lokalebooking" / "booking.py"
    clean = booking_py.read_text(encoding="utf-8")
    if not tests_pass(copy):
        failed += 1
        print("  FEJL dine tests er røde, før der er plantet noget. Gør dem grønne først (python -m pytest).")
    else:
        for bug, hint, body in MUTANTS:
            booking_py.write_text(clean + MUTANT_FRAME.replace("{body}", body), encoding="utf-8")
            caught = not tests_pass(copy)
            failed += not caught
            print(f"  {'OK  ' if caught else 'FEJL'} plantet fejl: {bug}"
                  + ("" if caught else f"\n       ikke fanget - mangler en test, der {hint}"))

print()
print("Alt er på plads: koden følger reglerne, og dine tests fanger de plantede fejl." if not failed
      else f"{failed} punkt(er) mangler. Se FEJL-linjerne ovenfor.")
sys.exit(1 if failed else 0)
