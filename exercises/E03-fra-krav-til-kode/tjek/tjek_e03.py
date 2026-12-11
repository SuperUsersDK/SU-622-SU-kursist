"""E03 check: does `find` give the right rooms? Independent of how you prompted the agent.

Run from your project folder (the one with the `lokalebooking` folder):

    python "<kursusmappe>\\exercises\\E03-fra-krav-til-kode\\tjek\\tjek_e03.py"

It runs your `python -m lokalebooking find ...` command against its own throwaway data (via LOKALEBOOKING_DATA_DIR),
so your data/ is never touched, and looks for the rooms in the output - whatever format you chose.
Exit code 0 means the right rooms are found. The "Husk" lines are advice, not pass/fail.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")


def room(room_id: str, capacity: int, equipment: list[str]) -> dict:
    return {"id": room_id, "name": room_id.capitalize(), "capacity": capacity, "equipment": equipment,
            "building": "main", "floor": 1}


def booking(booking_id: int, room_id: str, start: str, end: str) -> dict:
    return {"id": booking_id, "room_id": room_id, "title": "Taken", "organizer": "Check",
            "start": f"2026-12-09T{start}", "end": f"2026-12-09T{end}", "attendees": 2, "source": "cli"}


# Wednesday 9 December 2026, 08:30-09:30, 8 people. What each room tests is in the comment.
ROOMS = [
    room("alfa", 6, ["screen"]),               # too small
    room("bravo", 10, ["screen"]),             # booked 09:00-10:00: overlaps, but starts after 08:30 (BUG-1)
    room("charlie", 8, ["screen"]),            # free, exactly big enough - the best offer
    room("delta", 20, ["screen", "video"]),    # free, much bigger
    room("echo", 12, []),                      # free, but no screen
    room("foxtrot", 12, ["screen"]),           # booked 08:00-09:00: overlaps
    room("golf", 10, ["screen"]),              # booked 09:30-10:30: only touches, so free
]
BOOKINGS = [booking(1, "bravo", "09:00", "10:00"), booking(2, "foxtrot", "08:00", "09:00"),
            booking(3, "golf", "09:30", "10:30")]

QUESTION = ["find", "--date", "2026-12-09", "--start", "08:30", "--end", "09:30", "--attendees", "8"]


def find(data: Path, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "LOKALEBOOKING_DATA_DIR": str(data), "PYTHONUTF8": "1"}
    env.pop("CALENDAR_API_KEY", None)
    return subprocess.run([sys.executable, "-m", "lokalebooking", *args], capture_output=True, encoding="utf-8",
                          errors="replace", env=env, check=False)


def listed(output: str) -> dict[str, int]:
    """Room id -> position in the output, for the rooms the output mentions."""
    text = output.lower()
    return {r["id"]: m.start() for r in ROOMS if (m := re.search(rf"\b{r['id']}\b", text))}


if not (Path.cwd() / "lokalebooking").is_dir():
    sys.exit("Kan ikke finde lokalebooking. Kør tjekket fra projektmappen (cd $HOME\\lokalebooking).")

failed = 0


def report(ok: bool, text: str) -> None:
    global failed
    failed += not ok
    print(f"  {'OK  ' if ok else 'FEJL'} {text}")


with tempfile.TemporaryDirectory() as tmp:
    data = Path(tmp)
    for name, content in [("rooms.json", ROOMS), ("bookings.json", BOOKINGS), ("people.json", []),
                          ("catering_orders.json", [])]:
        (data / name).write_text(json.dumps(content), encoding="utf-8")

    print("find - onsdag 9. december 08:30-09:30, 8 personer, skærm\n")
    result = find(data, *QUESTION, "--equipment", "screen")
    if "invalid choice: 'find'" in result.stderr or result.returncode == 2 and "usage:" in result.stderr:
        print("  FEJL kommandoen findes ikke eller tager andre argumenter:\n")
        print("       " + (result.stderr.strip().splitlines() or [""])[-1])
        print("\n  Kravet siger: python -m lokalebooking find --date 2026-12-09 --start 08:30 --end 09:30 "
              "--attendees 8 --equipment screen")
        sys.exit(1)
    found = listed(result.stdout)
    report("traceback" not in (result.stdout + result.stderr).lower(), "kører uden fejl")
    report(all(r in found for r in ("charlie", "golf", "delta")),
           "finder de ledige lokaler med skærm og plads nok (Charlie, Golf, Delta)")
    if "charlie" not in found and "golf" in found and "delta" in found:
        print("       Charlie har 8 pladser til 8 personer - et fuldt lokale skal med. Genbruger find "
              "kapacitetsreglen fra create_booking? Den afviser et fuldt lokale (support-sag #4712, E04).")
    report("alfa" not in found, "udelader et lokale, der er for lille (Alfa, 6 pladser)")
    report("echo" not in found, "udelader et lokale uden skærm (Echo)")
    report("foxtrot" not in found, "udelader et lokale, der er optaget 08:00-09:00 (Foxtrot)")

    result = find(data, *QUESTION)
    report("echo" in listed(result.stdout), "uden --equipment kommer lokalet uden skærm med (Echo)")

    result = find(data, "find", "--date", "2026-12-09", "--start", "08:30", "--end", "09:30", "--attendees", "50")
    report("traceback" not in (result.stdout + result.stderr).lower() and not listed(result.stdout),
           "intet lokale passer (50 personer): ingen lokaler og ingen traceback")

    print("\nHusk:")
    order = [r for r in ("charlie", "golf", "delta") if r in found]
    best_first = order == sorted(order, key=found.get) and len(order) == 3
    print(f"  {'OK  ' if best_first else 'HUSK'} rækkefølge: mindste lokale, der er stort nok, først"
          + ("" if best_first else " - kun hvis det var jeres definition af 'bedste bud'"))
    print(f"  {'OK  ' if 'bravo' not in found else 'HUSK'} Bravo er optaget 09:00-10:00 og må ikke komme med"
          + ("" if "bravo" not in found else " - det er overlap-fejlen fra E04 (sag #4711). Godt fundet, hvis I så den"))
    saturday = find(data, "find", "--date", "2026-12-12", "--start", "08:30", "--end", "09:30", "--attendees", "8")
    print(f"  {'OK  ' if not listed(saturday.stdout) else 'HUSK'} lørdag 12. december giver ingen lokaler"
          + ("" if not listed(saturday.stdout) else " - bruger find de samme regler som book (hverdage 07-18)?"))

print()
print("Alt er på plads: find giver de rigtige lokaler." if not failed else f"{failed} punkt(er) mangler.")
sys.exit(1 if failed else 0)
