"""E09 check: does your hook give the agent the red tests? Independent of how you prompted the agent.

Run from your project folder (the one with the `lokalebooking` folder), with the project's .venv activated:

    python "<kursusmappe>\\exercises\\E09-hook-tests\\tjek\\tjek_e09.py"

Part 1 reads .claude/settings.json: valid JSON, a PostToolUse hook on exactly Edit and Write that runs run_tests.py.
Part 2 runs your hook command the way Claude Code does - in a temporary copy of your project, with a planted red test
and then without it - and looks at the exit code and stderr. Your project is never changed.
Exit code 0 means the hook is configured as specified and reports a red test to the agent. "Husk" lines are advice.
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

PROJECT = Path.cwd()
SETTINGS = PROJECT / ".claude" / "settings.json"
RED_TEST = "test_tjek_e09_planted_red"

if not (PROJECT / "lokalebooking").is_dir():
    sys.exit("Kan ikke finde lokalebooking. Kør tjekket fra projektmappen (cd $HOME\\lokalebooking).")

failed = 0


def report(ok: bool, text: str, hint: str = "") -> None:
    global failed
    failed += not ok
    print(f"  {'OK  ' if ok else 'FEJL'} {text}" + ("" if ok or not hint else f"\n       {hint}"))


def advice(ok: bool, text: str, hint: str = "") -> None:
    print(f"  {'OK  ' if ok else 'HUSK'} {text}" + ("" if ok or not hint else f" - {hint}"))


def git(*args: str) -> str | None:
    try:
        done = subprocess.run(["git", *args], capture_output=True, encoding="utf-8", errors="replace", check=False)
    except OSError:
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def matches_exactly_edit_and_write(matcher) -> bool:
    """Claude Code's rule: only letters, digits, _, -, space, comma and | means a list of exact tool names."""
    if not isinstance(matcher, str):
        return False
    if re.fullmatch(r"[\w\s,|-]*", matcher):
        return {name.strip() for name in re.split(r"[|,]", matcher)} == {"Edit", "Write"}
    try:
        pattern = re.compile(matcher)
    except re.error:
        return False
    hits = {tool for tool in ("Edit", "Write", "Read", "Bash", "PowerShell", "NotebookEdit", "Glob", "Grep")
            if pattern.search(tool)}
    return hits == {"Edit", "Write"}


def hooks_mentioning_run_tests(path: Path) -> bool:
    try:
        return "run_tests" in path.read_text(encoding="utf-8")
    except OSError:
        return False


def shell_for(handler: dict, command: str) -> list[str] | str:
    """Roughly how Claude Code runs a command hook: Git Bash on Windows (PowerShell if asked for), bash elsewhere."""
    if handler.get("shell") == "powershell":
        return [shutil.which("pwsh") or shutil.which("powershell") or "powershell", "-NoProfile", "-Command", command]
    if os.name == "nt":
        # Git for Windows' bash.exe: next to git.exe's folder, or in a standard install folder (git.exe may resolve
        # to another copy, e.g. MSYS2 when this check is run from Git Bash).
        git_exe = shutil.which("git")
        candidates = [Path(git_exe).resolve().parents[1] / "bin" / "bash.exe"] if git_exe else []
        candidates += [Path(os.environ[var]) / sub / "bin" / "bash.exe"
                       for var, sub in (("ProgramFiles", "Git"), ("ProgramW6432", "Git"), ("LOCALAPPDATA", "Programs/Git"))
                       if os.environ.get(var)]
        bash = next((c for c in candidates if c.is_file()), None)
        if bash:
            return [str(bash), "-c", command]
        print("  (Git Bash ikke fundet - hooket afprøves i cmd.exe, som ikke er den shell, Claude Code bruger)")
        return command  # str = cmd.exe via shell=True
    return [shutil.which("bash") or "/bin/sh", "-c", command]


def run_hook(copy: Path, handler: dict) -> subprocess.CompletedProcess:
    folder = copy.as_posix()
    command = handler["command"].replace("${CLAUDE_PROJECT_DIR}", folder).replace("$CLAUDE_PROJECT_DIR", folder)
    event = {"session_id": "tjek_e09", "hook_event_name": "PostToolUse", "cwd": str(copy), "tool_name": "Edit",
             "tool_input": {"file_path": str(copy / "lokalebooking" / "booking.py"), "old_string": "a",
                            "new_string": "b"},
             "tool_response": {"filePath": str(copy / "lokalebooking" / "booking.py"), "success": True}}
    args = shell_for(handler, command)
    env = {k: v for k, v in os.environ.items() if k not in ("LOKALEBOOKING_DATA_DIR", "CALENDAR_API_KEY")}
    return subprocess.run(args, shell=isinstance(args, str), input=json.dumps(event), capture_output=True,
                          encoding="utf-8", errors="replace", cwd=copy, timeout=300,
                          env={**env, "CLAUDE_PROJECT_DIR": str(copy), "PYTHONUTF8": "1"}, check=False)


print("Del 1 - konfigurationen\n")
report((PROJECT / ".claude" / "hooks" / "run_tests.py").is_file(), "run_tests.py ligger i .claude/hooks/",
       "Kopiér det fra kursusmappen (punkt 1).")
settings = None
if not SETTINGS.is_file():
    report(False, ".claude/settings.json findes", "Opret den i projektmappen (punkt 3).")
else:
    try:
        settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
        report(isinstance(settings, dict), ".claude/settings.json er gyldig JSON")
    except ValueError as error:
        report(False, ".claude/settings.json er gyldig JSON",
               "Filen starter med en BOM (gemt af Windows PowerShell 5.1 eller en editor). Gem den som UTF-8 uden "
               "BOM: i VS Code klik på 'UTF-8 with BOM' nederst, 'Save with Encoding', 'UTF-8'." if "BOM" in str(error)
               else f"{error} - kør `python -m json.tool .claude/settings.json`")

handler = None
if isinstance(settings, dict):
    post = (settings.get("hooks") or {}).get("PostToolUse") if isinstance(settings.get("hooks"), dict) else None
    hint = "Strukturen er \"hooks\" -> \"PostToolUse\" -> [ { \"matcher\": ..., \"hooks\": [ ... ] } ] (hint 1)."
    if post is None:
        wrong_place = [p.name for p in (PROJECT / ".claude" / "settings.local.json",
                                        Path.home() / ".claude" / "settings.json") if hooks_mentioning_run_tests(p)]
        report(False, "der er et PostToolUse-hook under \"hooks\"",
               f"Hooket ligger i {', '.join(wrong_place)} - specifikationen siger projektets .claude/settings.json."
               if wrong_place else hint)
    else:
        groups = [g for g in post if isinstance(g, dict)] if isinstance(post, list) else []
        report(bool(groups), "der er et PostToolUse-hook under \"hooks\"", hint)
        flat = [g for g in groups if "command" in g and "hooks" not in g]
        if flat:
            print("       \"command\" står direkte i gruppen - den skal ligge i en liste under \"hooks\" (hint 1).")
        good_matcher = [g for g in groups if matches_exactly_edit_and_write(g.get("matcher"))]
        report(bool(good_matcher), "matcheren rammer Edit og Write - og kun dem",
               f"Fandt {[g.get('matcher') for g in groups]}. Værktøjsnavnene er eksakte: \"Edit|Write\" (hint 2).")
        handlers = [h for g in good_matcher if isinstance(g.get("hooks"), list)
                    for h in g["hooks"] if isinstance(h, dict)]
        handler = next((h for h in handlers if h.get("type") == "command"
                        and isinstance(h.get("command"), str) and "run_tests.py" in h["command"]), None)
        report(handler is not None, "hooket har \"type\": \"command\" og kører run_tests.py",
               f"Fandt {handlers or 'ingen handlers'} under gruppens \"hooks\". \"hooks\" er en liste, og "
               f"\"command\" er én tekststreng." if good_matcher else "")

print("\nDel 2 - hooket afprøvet i en kopi af projektet\n")
if handler is None:
    print("  (springes over, til konfigurationen er på plads)")
    failed += 1
else:
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(shutil.copytree(PROJECT, Path(tmp) / "kopi",
                                    ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache")))
        red = copy / "tests" / f"{RED_TEST}.py"
        red.write_text(f"def {RED_TEST}():\n    assert False, 'planted by tjek_e09'\n", encoding="utf-8")
        try:
            result = run_hook(copy, handler)
        except subprocess.TimeoutExpired:
            result = None
        if result is None:
            report(False, "en rød test: hooket blev ikke færdigt inden for 5 minutter")
        else:
            seen = RED_TEST in result.stderr
            report(result.returncode == 2 and seen,
                   "en rød test: exit 2, og pytest-fejlen står på stderr, så agenten får den",
                   {1: "Exit 1: agenten får ikke besked. Kører hooket pytest direkte i stedet for run_tests.py?",
                    0: "Exit 0: hooket så ikke den røde test."}.get(result.returncode,
                   f"Exit {result.returncode}, og stderr nævner {'' if seen else 'ikke '}den røde test. "
                   f"Sidste linje: {(result.stderr.strip().splitlines() or ['(tom)'])[-1][:150]}"))
            red.unlink()
            result = run_hook(copy, handler)
            report(result.returncode == 0, "grønne tests: exit 0, så agenten hører intet",
                   f"Exit {result.returncode}. Er dine egne tests røde? Kør `python -m pytest`. "
                   f"Sidste linje: {(result.stderr.strip().splitlines() or ['(tom)'])[-1][:150]}")

print("\nHusk:")
if handler is not None:
    advice("CLAUDE_PROJECT_DIR" in handler["command"], "kommandoen bruger ${CLAUDE_PROJECT_DIR}",
           "så virker samme linje på alle maskiner og i alle shells")
if git("rev-parse", "--is-inside-work-tree"):
    tracked = git("ls-files", ".claude/settings.json", ".claude/hooks/run_tests.py") or ""
    committed = len(tracked.splitlines()) == 2 and not git("status", "--porcelain", "--", ".claude")
    advice(committed, ".claude/ er committet", "punkt 7 - sådan får holdet hooket med")

print()
print("Alt er på plads: hooket kører testene og giver agenten de røde tests." if not failed
      else f"{failed} punkt(er) mangler.")
sys.exit(1 if failed else 0)
