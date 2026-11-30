from datetime import date, datetime

import pytest

from lokalebooking.formatting import format_percent, render_table
from lokalebooking.timeutil import iter_days, parse_datetime, parse_week, week_start


def test_parse_datetime_accepts_space_and_t():
    assert parse_datetime("2026-12-09 09:30") == datetime(2026, 12, 9, 9, 30)
    assert parse_datetime("2026-12-09T09:30") == datetime(2026, 12, 9, 9, 30)


def test_parse_datetime_explains_the_format():
    with pytest.raises(ValueError, match="YYYY-MM-DD HH:MM"):
        parse_datetime("9/12 9:30")


def test_parse_week_returns_monday():
    assert parse_week("2026-W50") == date(2026, 12, 7)


def test_week_start():
    assert week_start(date(2026, 12, 10)) == date(2026, 12, 7)


def test_iter_days_includes_both_ends():
    assert len(list(iter_days(date(2026, 12, 7), date(2026, 12, 13)))) == 7


def test_render_table_aligns_columns():
    table = render_table(["Room", "Used"], [["Large", "50%"], ["Small", "5%"]], align_right={1})

    assert table.splitlines() == ["Room   Used", "-----  ----", "Large   50%", "Small    5%"]


def test_format_percent():
    assert format_percent(0.256) == "26%"


def test_parse_datetime_rejects_a_time_zone():
    with pytest.raises(ValueError, match="without a time zone"):
        parse_datetime("2026-12-09T09:30+01:00")
