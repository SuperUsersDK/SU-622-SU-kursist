import json
from datetime import datetime

import pytest

from lokalebooking.models import Booking
from lokalebooking.storage import Storage, StorageError


def test_round_trip_keeps_bookings(storage):
    bookings = storage.load_bookings()
    storage.save_bookings(bookings)

    assert storage.load_bookings() == bookings


def test_saves_minutes_only(storage):
    storage.save_bookings([
        Booking(id=7, room_id="small", title="T", organizer="X",
                start=datetime(2026, 12, 9, 9, 0), end=datetime(2026, 12, 9, 9, 30), attendees=2),
    ])

    raw = json.loads(storage.bookings_file.read_text(encoding="utf-8"))
    assert raw[0]["start"] == "2026-12-09T09:00"


def test_missing_bookings_file_means_no_bookings(tmp_path):
    assert Storage(tmp_path).load_bookings() == []


def test_missing_rooms_file_is_an_error(tmp_path):
    with pytest.raises(StorageError, match="Missing data file"):
        Storage(tmp_path).load_rooms()


def test_invalid_json_is_an_error(storage):
    storage.rooms_file.write_text("[{", encoding="utf-8")

    with pytest.raises(StorageError, match="not valid JSON"):
        storage.load_rooms()


def test_record_with_an_unknown_field_is_an_error(storage):
    storage.rooms_file.write_text(json.dumps([{"id": "x", "colour": "red"}]), encoding="utf-8")

    with pytest.raises(StorageError, match="invalid record"):
        storage.load_rooms()


def test_write_leaves_no_temporary_files(storage):
    storage.save_bookings(storage.load_bookings())

    assert not [p.name for p in storage.data_dir.iterdir() if p.suffix == ".tmp"]
