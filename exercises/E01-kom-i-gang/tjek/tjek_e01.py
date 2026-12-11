"""E01 check: is the project set up, and does `rooms --min-capacity N` work? Independent of how you prompted.

Run from your project folder (the one with the `lokalebooking` folder):

    python "<kursusmappe>\\exercises\\E01-kom-i-gang\\tjek\\tjek_e01.py"

The filter is tested against throwaway data (via LOKALEBOOKING_DATA_DIR), so your data/ is never touched.
Exit code 0 means everything is in place.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

ROOMS = [{"id": room_id, "name": room_id.capitalize(), "capacity": capacity, "equipment": [], "building": "main",
          "floor": 1} for room_id, capacity in [("lille", 4), ("mellem", 8), ("stor", 12)]]


def run(*args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, encoding="utf-8", errors="replace", env=env, check=False)


def shown(output: str) -> set[str]:
    return {r["id"] for r in ROOMS if re.search(rf"\b{r['id']}\b", output.lower())}


if not (Path.cwd() / "lokalebooking").is_dir():
    sys.exit("Kan ikke finde lokalebooking. Kør tjekket fra projektmappen (cd $HOME\\lokalebooking).")

failed = 0


def report(ok: bool, text: str) -> None:
    global failed
    failed += not ok
    print(f"  {'OK  ' if ok else 'FEJL'} {text}")


print("Opsætning\n")
report(shutil.which("claude") is not None, "claude findes på PATH (claude --version)")
tags = run("git", "tag").stdout.split()
report("start" in tags, "projektet er et Git-repository med tagget start")

print("\nrooms --min-capacity\n")
with tempfile.TemporaryDirectory() as tmp:
    data = Path(tmp)
    (data / "rooms.json").write_text(json.dumps(ROOMS), encoding="utf-8")
    for name in ("bookings.json", "people.json", "catering_orders.json"):
        (data / name).write_text("[]", encoding="utf-8")
    env = {**os.environ, "LOKALEBOOKING_DATA_DIR": str(data), "PYTHONUTF8": "1"}
    env.pop("CALENDAR_API_KEY", None)
    result = run(sys.executable, "-m", "lokalebooking", "rooms", "--min-capacity", "8", env=env)
    if result.returncode != 0:
        report(False, "rooms --min-capacity 8 virker: " + (result.stderr.strip().splitlines() or [""])[-1])
    else:
        report(shown(result.stdout) == {"mellem", "stor"},
               "viser lokaler med mindst 8 pladser – også dem med præcis 8 – og ikke de mindre")
    result = run(sys.executable, "-m", "lokalebooking", "rooms", env=env)
    report(result.returncode == 0 and shown(result.stdout) == {"lille", "mellem", "stor"},
           "uden filteret vises alle lokaler som før")

tests = run(sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider")
report(tests.returncode == 0, "python -m pytest er grøn")

print("\nHusk:")
added = run("git", "diff", "--numstat", "start", "--", "tests").stdout.split()
print(f"  {'OK  ' if added and added[0] != '0' else 'HUSK'} en ny test for filteret i tests/")
print(f"  {'OK  ' if not run('git', 'status', '--porcelain').stdout.strip() else 'HUSK'} ændringen er committet")

print()
print("Alt er på plads." if not failed else f"{failed} punkt(er) mangler.")
sys.exit(1 if failed else 0)
