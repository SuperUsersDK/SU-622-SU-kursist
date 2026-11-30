import pytest

from lokalebooking.cli import main


def test_rooms(cli_data, capsys):
    assert main(["rooms"]) == 0

    lines = capsys.readouterr().out.splitlines()
    assert [line.split()[0] for line in lines] == ["large", "small"]


def test_rooms_in_one_building(cli_data, capsys):
    assert main(["rooms", "--building", "annex"]) == 0

    lines = capsys.readouterr().out.splitlines()
    assert [line.split()[0] for line in lines] == ["large"]


def test_book_and_list(cli_data, capsys):
    assert main(["book", "--room", "small", "--title", "Stand-up", "--organizer", "Anna",
                 "--start", "2026-12-10 09:00", "--end", "2026-12-10 09:15", "--attendees", "3"]) == 0
    main(["bookings", "--date", "2026-12-10"])

    assert "Stand-up (Anna, 3 people)" in capsys.readouterr().out


def test_cancel_unknown_booking_is_an_error(cli_data, capsys):
    assert main(["bookings"]) == 0
    assert main(["cancel", "99"]) == 1
    assert "No booking with id 99" in capsys.readouterr().err


def test_report_for_a_week(cli_data, capsys):
    assert main(["report", "--week", "2026-W50"]) == 0

    out = capsys.readouterr().out
    assert "Period: 2026-12-07 - 2026-12-13" in out
    assert "Large" in out


def test_notify_without_api_key_is_an_error(cli_data, capsys, monkeypatch, tmp_path):
    monkeypatch.delenv("CALENDAR_API_KEY", raising=False)
    monkeypatch.setattr("lokalebooking.config.PROJECT_DIR", tmp_path)  # no .env there
    assert main(["book", "--room", "small", "--title", "Stand-up", "--organizer", "Anna",
                 "--start", "2026-12-10 09:00", "--end", "2026-12-10 09:15", "--attendees", "3",
                 "--notify"]) == 2

    captured = capsys.readouterr()
    assert "Booked #2" in captured.out
    assert "CALENDAR_API_KEY is not configured" in captured.err


def test_book_rejects_a_time_zone(cli_data, capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["book", "--room", "small", "--title", "Stand-up", "--organizer", "Anna",
              "--start", "2026-12-10T09:00+01:00", "--end", "2026-12-10 09:15", "--attendees", "3"])

    assert exit_info.value.code == 2
    assert "without a time zone" in capsys.readouterr().err
    assert len(cli_data.load_bookings()) == 1  # nothing was saved


def test_export_to_stdout_keeps_crlf_line_endings(cli_data, capsysbinary):
    assert main(["export", "--week", "2026-W50"]) == 0

    out = capsysbinary.readouterr().out
    assert out.startswith(b"BEGIN:VCALENDAR\r\n")
    assert b"\r\r\n" not in out
    assert b"SUMMARY:Planning\r\n" in out
