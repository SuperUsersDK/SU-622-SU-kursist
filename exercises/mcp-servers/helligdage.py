"""MCP server: Danish public holidays (used in exercise Ø06).

Register it with Claude Code (use the full path to this file):

    claude mcp add helligdage -- python /full/path/to/exercises/mcp-servers/helligdage.py

Tools:
    danish_holidays(year)  -> the holidays in a year, one per line
    is_holiday(date)       -> whether a date (YYYY-MM-DD) is a holiday

Holidays are computed, not looked up, so the server works offline.
Store Bededag was abolished from 2024 and is only included before that year.
"""

import datetime as dt

from mini_mcp import Server


def easter_sunday(year: int) -> dt.date:
    """Gregorian Easter Sunday (Anonymous Gregorian algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    weekday_shift = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * weekday_shift) // 451
    month, day = divmod(h + weekday_shift - 7 * m + 114, 31)
    return dt.date(year, month, day + 1)


def holidays(year: int) -> list[tuple[dt.date, str, bool]]:
    """(date, Danish name, official public holiday?) sorted by date."""
    easter = easter_sunday(year)
    days = [
        (dt.date(year, 1, 1), "Nytårsdag", True),
        (easter - dt.timedelta(days=3), "Skærtorsdag", True),
        (easter - dt.timedelta(days=2), "Langfredag", True),
        (easter, "Påskedag", True),
        (easter + dt.timedelta(days=1), "2. påskedag", True),
        (easter + dt.timedelta(days=39), "Kristi himmelfartsdag", True),
        (easter + dt.timedelta(days=49), "Pinsedag", True),
        (easter + dt.timedelta(days=50), "2. pinsedag", True),
        (dt.date(year, 6, 5), "Grundlovsdag", False),
        (dt.date(year, 12, 24), "Juleaftensdag", False),
        (dt.date(year, 12, 25), "Juledag", True),
        (dt.date(year, 12, 26), "2. juledag", True),
        (dt.date(year, 12, 31), "Nytårsaftensdag", False),
    ]
    if year < 2024:
        days.append((easter + dt.timedelta(days=26), "Store bededag", True))
    return sorted(days)


server = Server("helligdage", "1.0.0")


@server.tool(
    "List Danish public holidays for a year. Each line is 'YYYY-MM-DD  name  (official|common day off)'. "
    "'common day off' marks days most workplaces close although they are not official public holidays.",
    {"year": {"type": "integer", "description": "e.g. 2026"}},
)
def danish_holidays(year: int) -> str:
    year = int(year)
    if not 1900 <= year <= 2200:
        raise ValueError("year must be between 1900 and 2200")
    return "\n".join(
        f"{day.isoformat()}  {name}  ({'official' if official else 'common day off'})"
        for day, name, official in holidays(year)
    )


@server.tool(
    "Check whether a date is a Danish public holiday or common day off.",
    {"date": {"type": "string", "description": "YYYY-MM-DD"}},
)
def is_holiday(date: str) -> str:
    day = dt.date.fromisoformat(date)
    for holiday, name, official in holidays(day.year):
        if holiday == day:
            kind = "an official public holiday" if official else "a common day off (not official)"
            return f"{day.isoformat()} is {name}, {kind}."
    return f"{day.isoformat()} is not a holiday."


if __name__ == "__main__":
    server.run()
