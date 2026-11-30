import json
import os
import tempfile
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from .config import load_settings
from .models import Booking, CateringOrder, MenuItem, Person, Room


class StorageError(Exception):
    """Raised when a data file is missing or cannot be read."""


class Storage:
    """Reads and writes rooms, bookings and people as JSON files."""

    def __init__(self, data_dir: Path | str | None = None):
        self.data_dir = Path(data_dir) if data_dir else load_settings().data_dir
        self.rooms_file = self.data_dir / "rooms.json"
        self.bookings_file = self.data_dir / "bookings.json"
        self.people_file = self.data_dir / "people.json"
        self.menu_file = self.data_dir / "catering_menu.json"
        self.orders_file = self.data_dir / "catering_orders.json"

    # -- reading ---------------------------------------------------------

    def _read_json(self, path: Path) -> list[dict]:
        try:
            with path.open(encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            raise StorageError(f"Missing data file: {path}") from None
        except json.JSONDecodeError as error:
            raise StorageError(f"{path.name} is not valid JSON: {error}") from None

    def _records(self, path: Path, make):
        """Turn each JSON record into a model object; a broken record is a StorageError."""
        try:
            return [make(raw) for raw in self._read_json(path)]
        except (TypeError, KeyError, ValueError) as error:
            raise StorageError(f"{path.name} has an invalid record: {error}") from None

    def load_rooms(self) -> list[Room]:
        return self._records(self.rooms_file, lambda raw: Room(**raw))

    def load_bookings(self) -> list[Booking]:
        if not self.bookings_file.exists():
            return []
        return self._records(
            self.bookings_file,
            lambda raw: Booking(
                **{
                    **raw,
                    "start": datetime.fromisoformat(raw["start"]),
                    "end": datetime.fromisoformat(raw["end"]),
                }
            ),
        )

    def load_people(self) -> list[Person]:
        if not self.people_file.exists():
            return []
        return self._records(self.people_file, lambda raw: Person(**raw))

    def load_menu(self) -> list[MenuItem]:
        return self._records(self.menu_file, lambda raw: MenuItem(**raw))

    def load_orders(self) -> list[CateringOrder]:
        if not self.orders_file.exists():
            return []
        return self._records(self.orders_file, lambda raw: CateringOrder(**raw))

    # -- writing ---------------------------------------------------------

    def save_bookings(self, bookings: list[Booking]) -> None:
        raw_bookings = []
        for booking in sorted(bookings, key=lambda b: b.id):
            raw = asdict(booking)
            raw["start"] = booking.start.isoformat(timespec="minutes")
            raw["end"] = booking.end.isoformat(timespec="minutes")
            raw_bookings.append(raw)
        self._write_atomic(
            self.bookings_file,
            json.dumps(raw_bookings, indent=2, ensure_ascii=False) + "\n",
        )

    def save_orders(self, orders: list[CateringOrder]) -> None:
        raw_orders = [asdict(order) for order in sorted(orders, key=lambda o: o.id)]
        self._write_atomic(
            self.orders_file,
            json.dumps(raw_orders, indent=2, ensure_ascii=False) + "\n",
        )

    def _write_atomic(self, path: Path, text: str) -> None:
        """Write to a temporary file first, so a crash never leaves half a file."""
        fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            os.replace(tmp_name, path)
        except BaseException as error:
            Path(tmp_name).unlink(missing_ok=True)
            if isinstance(error, OSError):  # e.g. the file is open in another program on Windows
                raise StorageError(f"Could not write {path.name}: {error}") from None
            raise
