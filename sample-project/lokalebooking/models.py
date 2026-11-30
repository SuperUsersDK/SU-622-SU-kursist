from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Room:
    id: str
    name: str
    capacity: int
    equipment: list[str] = field(default_factory=list)
    building: str = "main"
    floor: int = 1

    def has_equipment(self, wanted: list[str]) -> bool:
        return all(item in self.equipment for item in wanted)


@dataclass
class Booking:
    id: int
    room_id: str
    title: str
    organizer: str
    start: datetime
    end: datetime
    attendees: int
    source: str = "cli"

    @property
    def duration_minutes(self) -> int:
        return int((self.end - self.start).total_seconds() // 60)


@dataclass
class Person:
    initials: str
    name: str
    email: str
    department: str

    @property
    def first_name(self) -> str:
        return self.name.split()[0]


@dataclass
class MenuItem:
    id: str
    name: str
    price_ore: int  # prices in øre (1/100 krone) to avoid rounding errors


@dataclass
class CateringOrder:
    id: int
    booking_id: int
    item_id: str
    quantity: int
