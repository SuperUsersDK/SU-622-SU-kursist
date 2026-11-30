import json

import pytest

from lokalebooking.booking import BookingService
from lokalebooking.directory import Directory
from lokalebooking.storage import Storage

ROOMS = [
    {"id": "small", "name": "Small", "capacity": 4, "equipment": [], "building": "main", "floor": 1},
    {"id": "large", "name": "Large", "capacity": 12, "equipment": ["screen"], "building": "annex", "floor": 2},
]

BOOKINGS = [
    {
        "id": 1,
        "room_id": "large",
        "title": "Planning",
        "organizer": "Mette",
        "start": "2026-12-09T09:00",
        "end": "2026-12-09T11:00",
        "attendees": 6,
        "source": "cli",
    },
]

PEOPLE = [
    {"initials": "MH", "name": "Mette Holm", "email": "mh@example.invalid", "department": "HR"},
    {"initials": "AB", "name": "Anna Berg", "email": "ab@example.invalid", "department": "Development"},
    {"initials": "AL", "name": "Anna Lind", "email": "al@example.invalid", "department": "Sales"},
]


@pytest.fixture(autouse=True)
def isolated_environment(tmp_path_factory, monkeypatch):
    """Keep every test away from the real data/ folder, .env and API key.

    A test that runs the CLI without cli_data gets an empty data folder and fails
    loudly instead of changing data/*.json. The project folder points at an empty
    temp folder, so no test reads the project's .env.
    """
    empty = tmp_path_factory.mktemp("no-data")
    monkeypatch.setenv("LOKALEBOOKING_DATA_DIR", str(empty))
    monkeypatch.delenv("CALENDAR_API_KEY", raising=False)
    monkeypatch.setattr("lokalebooking.config.PROJECT_DIR", tmp_path_factory.mktemp("no-project"))


@pytest.fixture
def storage(tmp_path):
    (tmp_path / "rooms.json").write_text(json.dumps(ROOMS), encoding="utf-8")
    (tmp_path / "bookings.json").write_text(json.dumps(BOOKINGS), encoding="utf-8")
    (tmp_path / "people.json").write_text(json.dumps(PEOPLE), encoding="utf-8")
    return Storage(tmp_path)


@pytest.fixture
def service(storage):
    return BookingService(storage)


@pytest.fixture
def directory(storage):
    return Directory.from_storage(storage)


@pytest.fixture
def cli_data(storage, monkeypatch):
    """Point the CLI at the test data instead of data/."""
    monkeypatch.setenv("LOKALEBOOKING_DATA_DIR", str(storage.data_dir))
    return storage
