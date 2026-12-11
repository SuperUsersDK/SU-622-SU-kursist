"""E06 check: is the skill there, and is the helligdage MCP server connected? Independent of how you prompted the agent.

Run from your project folder (the one with the `lokalebooking` folder):

    python "<kursusmappe>\\exercises\\E06-skill-og-mcp\\tjek\\tjek_e06.py"

Part A reads .claude/skills/ny-regel/SKILL.md. Part B finds the helligdage server where `claude mcp add` saves it
(~/.claude.json for this project, or .mcp.json / user scope), starts it the way Claude Code would and asks for its
tools. It does not call `claude` and changes nothing. Exit code 0 means both parts are in place. The "Husk" lines are
advice, not pass/fail: whether the agent used the server, and whether you checked its answer, only you can see.
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

PROJECT = Path.cwd()
SKILL = PROJECT / ".claude" / "skills" / "ny-regel" / "SKILL.md"
SERVER = "helligdage"
TOOLS = {"danish_holidays", "is_holiday"}
HELLIGDAGE = Path(__file__).resolve().parents[2] / "mcp-servers" / "helligdage.py"   # <kursusmappe>/exercises/...

if not (PROJECT / "lokalebooking").is_dir():
    sys.exit("Kan ikke finde lokalebooking. Kør tjekket fra projektmappen (cd $HOME\\lokalebooking).")

failed = 0


def report(ok: bool, text: str, hint: str = "") -> None:
    global failed
    failed += not ok
    print(f"  {'OK  ' if ok else 'FEJL'} {text}" + ("" if ok or not hint else f"\n       {hint}"))


def advice(ok: bool, text: str, hint: str = "") -> None:
    print(f"  {'OK  ' if ok else 'HUSK'} {text}" + ("" if ok or not hint else f" - {hint}"))


def frontmatter(text: str) -> dict[str, str] | None:
    """The simple YAML frontmatter of a SKILL.md as {key: value}, or None if it is missing or malformed."""
    lines = text.lstrip("﻿").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        return None
    fields: dict[str, str] = {}
    key = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if m := re.match(r"([A-Za-z_][\w-]*):(?:\s+(.*))?$", line):
            key, value = m.group(1), (m.group(2) or "").strip()
            fields[key] = "" if value in (">", "|", ">-", "|-") else value.strip("'\"")
        elif key and line[:1] in (" ", "\t"):          # continuation of a folded or multi-line value
            fields[key] = (fields[key] + " " + line.strip().lstrip("- ")).strip()
        else:
            return None
    return fields


def same_folder(a: str, b: Path) -> bool:
    try:
        return os.path.normcase(str(Path(a).resolve())) == os.path.normcase(str(b.resolve()))
    except (OSError, ValueError):
        return False


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def find_server() -> tuple[dict | None, str, list[str]]:
    """(config, where it was found, other project folders that have it)."""
    configs = [Path(os.environ["CLAUDE_CONFIG_DIR"]) / ".claude.json"] if os.environ.get("CLAUDE_CONFIG_DIR") else []
    configs.append(Path.home() / ".claude.json")
    datas = [load_json(config) for config in configs]
    elsewhere: list[str] = []
    for data in datas:                                   # local scope: `claude mcp add` without --scope
        for folder, settings in (data.get("projects") or {}).items():
            servers = (settings or {}).get("mcpServers") or {}
            if SERVER in servers:
                if same_folder(folder, PROJECT):
                    return servers[SERVER], "local (kun dette projekt)", []
                elsewhere.append(folder)
    project_servers = load_json(PROJECT / ".mcp.json").get("mcpServers") or {}
    if SERVER in project_servers:                        # --scope project
        return project_servers[SERVER], "project (.mcp.json)", []
    for data in datas:                                   # --scope user
        if SERVER in (data.get("mcpServers") or {}):
            return data["mcpServers"][SERVER], "user (alle dine projekter)", []
    return None, "", elsewhere


def list_tools(server: dict) -> tuple[set[str], str]:
    """Start the server as Claude Code would (stdio) and ask for its tools. Returns (tool names, problem)."""
    if server.get("type", "stdio") != "stdio" or not server.get("command"):
        return set(), f"forventede en lokal server med en kommando, fandt type {server.get('type')!r}"
    command = shutil.which(server["command"]) or server["command"]
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "tjek_e06", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    ]
    try:
        done = subprocess.run([command, *server.get("args", [])], input="\n".join(map(json.dumps, requests)) + "\n",
                              capture_output=True, encoding="utf-8", errors="replace", timeout=30, cwd=PROJECT,
                              env={**os.environ, **(server.get("env") or {}), "PYTHONUTF8": "1"}, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        return set(), f"serveren kunne ikke startes: {error}"
    for line in done.stdout.splitlines():
        try:
            reply = json.loads(line)
        except ValueError:
            continue
        if reply.get("id") == 2:
            return {tool.get("name") for tool in (reply.get("result") or {}).get("tools", [])}, ""
    last = (done.stderr.strip().splitlines() or ["intet svar"])[-1]
    return set(), f"serveren svarede ikke på tools/list: {last}"


print("Del A - skillen\n")
if not SKILL.is_file():
    others = sorted(p.parent.name for p in (PROJECT / ".claude" / "skills").glob("*/SKILL.md"))
    report(False, "der findes en .claude/skills/ny-regel/SKILL.md",
           f"Fandt i stedet: {', '.join(others)}. Øvelsen beder om mappen ny-regel." if others
           else "Lav den i Del A, punkt 1 (i projektmappen, ikke i ~/.claude/skills/).")
    fields = None
else:
    report(True, "der findes en .claude/skills/ny-regel/SKILL.md")
    skill_text = SKILL.read_text(encoding="utf-8", errors="replace")
    fields = frontmatter(skill_text)
    report(fields is not None, "frontmatter er gyldig (mellem to linjer med ---, en nøgle: værdi pr. linje)",
           "Første linje skal være ---, så felterne som `description: ...`, og så en linje med --- igen.")
    report(bool(fields and fields.get("description")), "frontmatter har en description",
           "Uden description falder Claude Code tilbage på første linje, og agenten vælger sjældent skillen selv.")

print("\nDel B - MCP-serveren\n")
server, scope, elsewhere = find_server()
report(server is not None, f"{SERVER} er tilføjet til projektet" + (f" - scope {scope}" if server else ""),
       f"Den er tilføjet i en anden mappe: {', '.join(elsewhere)}. Kør `claude mcp add` igen fra projektmappen."
       if elsewhere else f"Kør `claude mcp add helligdage -- python {HELLIGDAGE.as_posix()}` "
                         "i terminalen, mens du står i projektmappen.")
if server is not None:
    tools, problem = list_tools(server)
    report(TOOLS <= tools, "serveren starter og har de to værktøjer danish_holidays og is_holiday",
           problem or f"Fandt værktøjerne {sorted(tools)}. Tjek stien med `claude mcp get helligdage`.")

print("\nHusk:")
if fields:
    description = fields.get("description", "")
    advice(bool(re.search(r"\b(brug|bruges|når|hvornår|use|when|whenever)\b", description, re.IGNORECASE)),
           "description siger, hvornår skillen skal bruges", "fx 'Brug når der skal tilføjes en forretningsregel'")
    if fields.get("name") and fields["name"] != "ny-regel":
        advice(False, f"name er {fields['name']!r}", "så hedder skillen /" + fields["name"] + ", ikke /ny-regel")
    always = re.search(r"data/\*?\.?json|naiv|naive|tzinfo", skill_text, re.IGNORECASE)
    advice(not always, "skillen beskriver fremgangsmåden; det, der altid gælder, står i CLAUDE.md",
           "skillen nævner '" + always.group(0) + "' - hører det i CLAUDE.md? (Del A, punkt 4)" if always else "")
if server is not None:
    script = next((str(a) for a in server.get("args", []) if "helligdage.py" in str(a)), "")
    advice(not script or Path(script).is_absolute(), "serveren startes med den fulde sti til helligdage.py",
           "en relativ sti virker kun fra én mappe")
advice(False, "brugte agenten faktisk serveren i Del B?",
       "find kaldet i transcriptet, og kontrollér svaret mod de faste fakta (punkt 4)")

print()
print("Alt er på plads: skillen findes, og helligdage-serveren er tilsluttet med sine to værktøjer." if not failed
      else f"{failed} punkt(er) mangler.")
sys.exit(1 if failed else 0)
