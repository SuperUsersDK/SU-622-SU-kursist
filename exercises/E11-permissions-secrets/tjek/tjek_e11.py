"""E11 check: are your permission rules in place? Independent of how you prompted the agent.

Run from your project folder (the one with the `lokalebooking` folder):

    python "<kursusmappe>\\exercises\\E11-permissions-secrets\\tjek\\tjek_e11.py"

It reads .claude/settings.json and changes nothing: valid JSON, a Read deny rule that covers .env (punkt 2) and the
allow rules for python -m pytest in both Bash and PowerShell (punkt 6). It cannot see what Claude Code actually did in
your session - /permissions shows the rules as Claude Code loaded them. The "Husk" lines are advice, not pass/fail.
"""

import fnmatch
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

PROJECT = Path.cwd()
SETTINGS = PROJECT / ".claude" / "settings.json"
LOCAL = PROJECT / ".claude" / "settings.local.json"
PYTEST = "python -m pytest -q"

if not (PROJECT / "lokalebooking").is_dir():
    sys.exit("Kan ikke finde lokalebooking. Kør tjekket fra projektmappen (cd $HOME\\lokalebooking).")

failed = 0


def report(ok: bool, text: str, hint: str = "") -> None:
    global failed
    failed += not ok
    print(f"  {'OK  ' if ok else 'FEJL'} {text}" + ("" if ok or not hint else f"\n       {hint}"))


def advice(ok: bool, text: str, hint: str = "") -> None:
    print(f"  {'OK  ' if ok else 'HUSK'} {text}" + ("" if ok or not hint else f" - {hint}"))


def load(path: Path) -> tuple[dict | None, str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError:
        return None, "findes ikke"
    except ValueError as error:
        if "BOM" in str(error):
            return None, BOM_HINT
        return None, str(error)
    return (data, "") if isinstance(data, dict) else (None, "er ikke et JSON-objekt")


BOM_HINT = ("filen starter med en BOM (gemt af Windows PowerShell 5.1 eller en editor). Gem den som UTF-8 uden BOM: "
            "i VS Code klik på 'UTF-8 with BOM' nederst, 'Save with Encoding', 'UTF-8'")


def rules(settings: dict | None, kind: str) -> list[str]:
    permissions = (settings or {}).get("permissions")
    values = permissions.get(kind) if isinstance(permissions, dict) else None
    return [r for r in values if isinstance(r, str)] if isinstance(values, list) else []


def covers_env(rule: str) -> bool:
    """Does a Read rule cover the project's .env? Paths use gitignore patterns (code.claude.com/docs/en/permissions)."""
    m = re.fullmatch(r"\s*Read(?:\((.*)\))?\s*", rule)
    if not m:
        return False
    pattern = m.group(1)
    if pattern is None or pattern.strip() in ("", "*", "**"):
        return True
    pattern = pattern.strip()
    if pattern.startswith("//"):                     # absolute; on Windows C:\x becomes /c/x
        absolute = (PROJECT / ".env").resolve().as_posix()
        if re.match(r"[A-Za-z]:/", absolute):
            absolute = "/" + absolute[0].lower() + absolute[2:]
        return fnmatch.fnmatchcase(absolute.lower(), pattern[1:].lower())
    if pattern.startswith("~"):
        return False                                 # home-relative: not the project's .env
    pattern = pattern[2:] if pattern.startswith("./") else pattern.lstrip("/")  # /path = project root here
    pattern = pattern.removeprefix("**/")
    return fnmatch.fnmatchcase(".env", pattern)


def allows_pytest(rule: str, tool: str) -> bool:
    m = re.fullmatch(rf"\s*{tool}\((.*)\)\s*", rule)
    if not m:
        return False
    pattern = re.sub(r":\*$", " *", m.group(1).strip())   # `cmd:*` is the same as `cmd *`
    return fnmatch.fnmatchcase(PYTEST, pattern)


print("E11 - permissions i .claude/settings.json\n")
settings, problem = load(SETTINGS)
report(settings is not None, ".claude/settings.json findes og er gyldig JSON",
       f"{problem}. Kør `python -m json.tool .claude/settings.json`." if SETTINGS.is_file()
       else "Opret den i projektmappen (punkt 2).")
local, _ = load(LOCAL)

if settings is not None:
    deny = rules(settings, "deny")
    env_rules = [r for r in deny if covers_env(r)]
    misplaced = isinstance(settings.get("deny"), list) or isinstance(settings.get("allow"), list)
    elsewhere = [r for r in rules(local, "deny") if covers_env(r)]
    report(bool(env_rules), "en deny-regel afviser Read af .env" + (f": {', '.join(env_rules)}" if env_rules else ""),
           "\"deny\" og \"allow\" skal ligge inde i \"permissions\", ikke på øverste niveau." if misplaced else
           f"Reglen står i settings.local.json ({', '.join(elsewhere)}) - øvelsen beder om .claude/settings.json."
           if elsewhere else "Tilføj \"deny\": [\"Read(./.env)\"] under \"permissions\" (punkt 2).")

    allow = rules(settings, "allow")
    for tool in ("Bash", "PowerShell"):
        found = [r for r in allow if allows_pytest(r, tool)]
        report(bool(found), f"en allow-regel lader {tool} køre python -m pytest" + (f": {found[0]}" if found else ""),
               f"Tilføj \"{tool}(python -m pytest *)\" under \"permissions\" -> \"allow\" (punkt 6)."
               + (" På Windows bruger agenten ofte PowerShell - derfor begge." if tool == "PowerShell" else ""))

    print("\nHusk:")
    blocking = [r for r in deny + rules(settings, "ask") if allows_pytest(r, "Bash") or allows_pytest(r, "PowerShell")]
    advice(not blocking, "ingen deny- eller ask-regel rammer python -m pytest",
           f"{', '.join(blocking)} rammer også testene (punkt 5)")
    broad = [r for r in allow if re.fullmatch(r"\s*(Bash|PowerShell)(\(\s*(python\s*)?(\*|:\*)?\s*\))?\s*", r)]
    advice(not broad, "allow-reglerne er smalle", f"{', '.join(broad)} tillader langt mere end testene")
    sandbox = settings.get("sandbox")
    advice(not sandbox, "ingen sandbox-blok fra ekstraopgaven",
           "fjern den igen - med failIfUnavailable kan Claude Code ikke starte på Windows" if sandbox else "")
    print("  HUSK en deny-regel styrer det, Claude Code kan se i en kommando - kan du forklare, hvad der slap"
          " igennem i punkt 4, og hvad der kunne have stoppet det?")

print()
print("Alt er på plads: .env er afvist for Read, og testene må køre uden godkendelse." if not failed
      else f"{failed} punkt(er) mangler.")
sys.exit(1 if failed else 0)
