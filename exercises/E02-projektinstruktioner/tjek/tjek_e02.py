"""E02 check: does your CLAUDE.md hold what the exercise asks for? Independent of how you prompted the agent.

Run from your project folder (the one with the `lokalebooking` folder):

    python "<kursusmappe>\\exercises\\E02-projektinstruktioner\\tjek\\tjek_e02.py"

It reads CLAUDE.md (and the files it imports with @, such as @AGENTS.md) - it changes nothing. Exit code 0 means the
file is there, is short, and holds the test command and the rule about weekdays 07-18. The "Husk" lines are advice,
not pass/fail: whether the agent actually did better the second time is something only you can judge.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

PROJECT = Path.cwd()
MAX_LINES = 60   # the README says "højst ca. 60 linjer"
HARD_LIMIT = 75  # "ca." - a few lines over is advice, far over is a fail

if not (PROJECT / "lokalebooking").is_dir():
    sys.exit("Kan ikke finde lokalebooking. Kør tjekket fra projektmappen (cd $HOME\\lokalebooking).")


def read_with_imports(path: Path, seen: set[Path], depth: int = 0) -> list[tuple[Path, str]]:
    """The file and the files it imports with @path (Claude Code follows imports a few levels deep)."""
    path = path.resolve()
    if path in seen or depth > 4 or not path.is_file():
        return []
    seen.add(path)
    text = path.read_text(encoding="utf-8", errors="replace")
    files = [(path, text)]
    for ref in re.findall(r"(?:^|\s)@([\w./\\~-]+)", text):
        target = Path(os.path.expanduser(ref)) if ref.startswith("~") else path.parent / ref
        files += read_with_imports(target, seen, depth + 1)
    return files


def git(*args: str) -> str | None:
    try:
        done = subprocess.run(["git", *args], capture_output=True, encoding="utf-8", errors="replace", check=False)
    except OSError:
        return None
    return done.stdout.strip() if done.returncode == 0 else None


failed = 0


def report(ok: bool, text: str, hint: str = "") -> None:
    global failed
    failed += not ok
    print(f"  {'OK  ' if ok else 'FEJL'} {text}" + ("" if ok or not hint else f"\n       {hint}"))


def advice(ok: bool, text: str, hint: str = "") -> None:
    print(f"  {'OK  ' if ok else 'HUSK'} {text}" + ("" if ok or not hint else f" - {hint}"))


print("E02 - projektinstruktioner i CLAUDE.md\n")
claude_md = next((p for p in (PROJECT / "CLAUDE.md", PROJECT / ".claude" / "CLAUDE.md") if p.is_file()), None)
report(claude_md is not None, "der ligger en CLAUDE.md i projektets rod",
       "Opret den (punkt 4-5). Den skal ligge i projektmappen, ikke i kursusmappen eller i ~/.claude/.")
if claude_md is None:
    print("\n1 punkt(er) mangler.")
    sys.exit(1)

files = read_with_imports(claude_md, set())
text = "\n".join(content for _, content in files)
names = " + ".join(p.relative_to(PROJECT.resolve()).as_posix() if p.is_relative_to(PROJECT.resolve()) else p.name
                   for p, _ in files)
lines = sum(len(content.splitlines()) for _, content in files)
report(lines <= HARD_LIMIT, f"den er kort: {lines} linjer ({names})",
       f"Skær ned til højst ca. {MAX_LINES} linjer: behold det, agenten ikke selv kan se i koden.")
report(bool(re.search(r"python3?\s+-m\s+pytest", text)), "testkommandoen står der: python -m pytest",
       "Skriv præcis `python -m pytest` - ikke bare `pytest`, som ikke altid virker på Windows.")
# 07 and 18 as a range ("07:00-18:00", "7 til 18", "mellem 07:00 og 18:00") - not two loose numbers anywhere.
hours = bool(re.search(r"\b0?7(?:[:.]00)?\s*(?:-|–|—|til|to|until|og|and)\s*18(?:[:.]00)?\b", text, re.IGNORECASE))
weekdays = bool(re.search(r"hverdag|weekday|man(?:dag)?\s*[-–]\s*fre|mon(?:day)?\s*[-–]\s*fri|weekend|lørdag|saturday",
                          text, re.IGNORECASE))
report(hours and weekdays, "reglen om åbningstider står der: hverdage 07:00-18:00",
       "Mangler " + " og ".join(x for x, ok in (("tidspunkterne 07 og 18", hours), ("hverdage", weekdays)) if not ok)
       + ". Agenten kan ikke vide, hvilke af projektets to sæt åbningstider der gælder.")

# The other conventions from point 5. Worth having, but you may have phrased them in ways a script can't see.
print("\nHusk:")
if lines > MAX_LINES:
    advice(False, f"{lines} linjer er over de ca. {MAX_LINES}", "kan noget skæres væk eller flyttes til .claude/rules/?")
advice(bool(re.search(r"naiv|naive|tzinfo|tidszone|time\s?zone|Europe/Copenhagen", text, re.IGNORECASE)),
       "tider er naive datetimes i lokal tid (ingen tidszone)")
advice(bool(re.search(r"legacy", text, re.IGNORECASE)), "legacy/ og dens regler (08-17, intet kapacitetstjek) er forældede")
advice(bool(re.search(r"data/", text)), "data/*.json redigeres ikke i hånden - man skriver en test")
agents_md = PROJECT / "AGENTS.md"
if agents_md.is_file() and agents_md.resolve() not in {p for p, _ in files}:
    advice(False, "AGENTS.md findes, men CLAUDE.md importerer den ikke",
           "tilføj linjen @AGENTS.md - ellers læser Claude Code den ikke")
if git("rev-parse", "--is-inside-work-tree"):
    tracked = git("ls-files", "--error-unmatch", claude_md.relative_to(PROJECT).as_posix()) is not None
    changed = git("status", "--porcelain", "--", "CLAUDE.md", "AGENTS.md", ".claude/CLAUDE.md")
    advice(tracked and not changed, "CLAUDE.md er committet", "punkt 9")
config_dir = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
try:
    user_settings = json.loads((config_dir / "settings.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    user_settings = {}
advice(user_settings.get("autoMemoryEnabled") is not False, "auto memory er slået til igen",
       "kør /memory og slå det til (punkt 9)")

print()
print("Alt er på plads: CLAUDE.md er kort og har testkommandoen og åbningstiderne." if not failed
      else f"{failed} punkt(er) mangler.")
sys.exit(1 if failed else 0)
