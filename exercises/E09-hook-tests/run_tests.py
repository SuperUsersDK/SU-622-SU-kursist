"""PostToolUse hook: run the tests after Claude edits a Python file.

Copy this file to .claude/hooks/run_tests.py in your project.

Claude Code sends the hook a JSON event on stdin. The exit code decides who
hears about the result:
  exit 0          -> nothing is shown to Claude
  exit 2          -> stderr is shown to Claude (the edit has already happened)
  any other code  -> only a short notice for you; Claude is not told
pytest exits with 1 when a test fails, so we translate that into exit 2.
"""

import json
import os
import subprocess
import sys

# Claude Code talks UTF-8; Windows would otherwise default to cp1252.
sys.stdin.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

event = json.load(sys.stdin)
file_path = (event.get("tool_input") or {}).get("file_path") or ""
if not file_path.endswith(".py"):
    sys.exit(0)  # only run the tests when Python code changed

result = subprocess.run(
    [sys.executable, "-m", "pytest", "-q"],
    capture_output=True,
    encoding="utf-8",
    errors="replace",
    cwd=os.environ.get("CLAUDE_PROJECT_DIR"),
    env={**os.environ, "PYTHONUTF8": "1"},  # pytest writes UTF-8 too, so æøå reach Claude intact
    check=False,
)
if result.returncode not in (0, 5):  # 5 = no tests collected, not a failure
    # The end holds the failures; stderr explains errors such as a missing pytest.
    print((result.stdout + result.stderr)[-3000:], file=sys.stderr)
    sys.exit(2)
