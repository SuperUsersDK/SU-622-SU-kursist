from pathlib import Path

import pytest

from lokalebooking.legacy.outlook_import import import_outlook_export, read_export

HEADER = "Subject;Start Date;Start Time;End Date;End Time;Location;Organizer;Attendees\n"


def write_export(tmp_path: Path, *rows: str) -> Path:
    path = tmp_path / "export.csv"
    path.write_text("\ufeff" + HEADER + "".join(r + "\n" for r in rows), encoding="utf-8")
    return path


def test_imports_a_booking(storage, tmp_path):
    path = write_export(tmp_path, "Kick-off;04-01-2027;09:00;04-01-2027;11:00;Large;Jens;8")

    result = import_outlook_export(storage, path)

    assert [b.title for b in result.imported] == ["Kick-off"]
    assert storage.load_bookings()[-1].source == "outlook-import"


def test_dry_run_saves_nothing(storage, tmp_path):
    path = write_export(tmp_path, "Kick-off;04-01-2027;09:00;04-01-2027;11:00;Large;Jens;8")

    import_outlook_export(storage, path, dry_run=True)

    assert len(storage.load_bookings()) == 1


def test_unknown_room_is_skipped(storage, tmp_path):
    path = write_export(tmp_path, "Board;06-01-2027;10:00;06-01-2027;12:00;Boardroom;Jens;7")

    result = import_outlook_export(storage, path)

    assert result.imported == []
    assert "unknown room" in result.skipped[0]


def test_clash_with_existing_booking_is_skipped(storage, tmp_path):
    path = write_export(tmp_path, "Clash;09-12-2026;10:00;09-12-2026;12:00;Large;Jens;4")

    result = import_outlook_export(storage, path)

    assert "already booked" in result.skipped[0]


def test_missing_columns(tmp_path):
    path = tmp_path / "export.csv"
    path.write_text("Subject;Start\nX;Y\n", encoding="utf-8")

    with pytest.raises(ValueError, match="missing columns"):
        read_export(path)
