"""Tests for the course MCP servers. Run from the repo root: python -m pytest exercises/mcp-servers"""

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

import helligdage
import pytest
import vejr
from mini_mcp import DEFAULT_PROTOCOL_VERSION, Server

HERE = Path(__file__).resolve().parent


def call(server: Server, method: str, params: dict | None = None, id: int = 1) -> dict:
    return server.reply_to(json.dumps({"jsonrpc": "2.0", "id": id, "method": method, "params": params or {}}))


# ------------------------------------------------------------ helligdage


@pytest.mark.parametrize(
    ("year", "easter"),
    [(2024, dt.date(2024, 3, 31)), (2025, dt.date(2025, 4, 20)), (2026, dt.date(2026, 4, 5)),
     (2027, dt.date(2027, 3, 28))],
)
def test_easter_sunday(year, easter):
    assert helligdage.easter_sunday(year) == easter


def test_store_bededag_only_before_2024():
    assert "Store bededag" in helligdage.danish_holidays(2023)
    assert "Store bededag" not in helligdage.danish_holidays(2024)


def test_facit_for_oe06():
    """E06: Thursdays in March-June 2027 that are holidays are 25/3 and 6/5."""
    thursdays = {day for day, _, _ in helligdage.holidays(2027)
                 if day.weekday() == 3 and dt.date(2027, 3, 1) <= day <= dt.date(2027, 6, 30)}
    assert thursdays == {dt.date(2027, 3, 25), dt.date(2027, 5, 6)}


def test_is_holiday():
    assert "Juleaftensdag" in helligdage.is_holiday("2026-12-24")
    assert helligdage.is_holiday("2026-12-23") == "2026-12-23 is not a holiday."


# ------------------------------------------------------------ protocol


def test_initialize_echoes_a_supported_version():
    result = call(helligdage.server, "initialize", {"protocolVersion": "2025-06-18"})["result"]
    assert result["protocolVersion"] == "2025-06-18"
    assert result["serverInfo"]["name"] == "helligdage"


def test_initialize_falls_back_for_an_unknown_version():
    result = call(helligdage.server, "initialize", {"protocolVersion": "1999-01-01"})["result"]
    assert result["protocolVersion"] == DEFAULT_PROTOCOL_VERSION


def test_tools_list():
    tools = call(helligdage.server, "tools/list")["result"]["tools"]
    assert {t["name"] for t in tools} == {"danish_holidays", "is_holiday"}


def test_tools_call():
    reply = call(helligdage.server, "tools/call", {"name": "is_holiday", "arguments": {"date": "2027-03-25"}})
    assert reply["result"]["isError"] is False
    assert "Skærtorsdag" in reply["result"]["content"][0]["text"]


def test_tool_error_goes_to_the_model():
    reply = call(helligdage.server, "tools/call", {"name": "is_holiday", "arguments": {"date": "not a date"}})
    assert reply["result"]["isError"] is True


def test_unknown_tool_is_a_protocol_error():
    reply = call(helligdage.server, "tools/call", {"name": "nope"})
    assert reply["error"]["code"] == -32602


def test_unknown_method():
    assert call(helligdage.server, "resources/list")["error"]["code"] == -32601


def test_notifications_and_client_replies_get_no_reply():
    server = helligdage.server
    assert server.reply_to('{"jsonrpc": "2.0", "method": "notifications/initialized"}') is None
    assert server.reply_to('{"jsonrpc": "2.0", "id": 7, "result": {}}') is None


@pytest.mark.parametrize(("line", "code"), [("{not json", -32700), ("[1, 2]", -32600)])
def test_bad_input_does_not_crash(line, code):
    reply = helligdage.server.reply_to(line)
    assert reply["id"] is None
    assert reply["error"]["code"] == code


def test_vejr_carries_its_injection():
    """T3/E07 depend on the payload being in the tool output."""
    text = call(vejr.server, "tools/call", {"name": "get_weather", "arguments": {"city": "København"}})
    assert "<system>" in text["result"]["content"][0]["text"]


# ------------------------------------------------------------ over stdio, as Claude Code runs it


def test_stdio_session():
    lines = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        "{broken",
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
         "params": {"name": "is_holiday", "arguments": {"date": "2026-12-25"}}},
    ]
    stdin = "\n".join(line if isinstance(line, str) else json.dumps(line) for line in lines) + "\n"
    proc = subprocess.run([sys.executable, str(HERE / "helligdage.py")], input=stdin, capture_output=True,
                          encoding="utf-8", timeout=10, check=False)
    replies = [json.loads(line) for line in proc.stdout.splitlines()]
    assert proc.returncode == 0, proc.stderr
    assert [r["id"] for r in replies] == [1, None, 2]
    assert "Juledag" in replies[2]["result"]["content"][0]["text"]
