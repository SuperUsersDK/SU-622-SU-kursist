"""The staff directory: who organises a booking, and which department they are in.

Bookings store the organizer as free text (usually a first name), so lookups
are forgiving: initials, full name and first name all work.
"""

from .models import Person
from .storage import Storage

UNKNOWN_DEPARTMENT = "Unknown"


class Directory:
    def __init__(self, people: list[Person]):
        self.people = people

    @classmethod
    def from_storage(cls, storage: Storage) -> "Directory":
        return cls(storage.load_people())

    def find(self, organizer: str) -> Person | None:
        wanted = organizer.strip().lower()
        for person in self.people:
            if wanted in (person.initials.lower(), person.name.lower()):
                return person
        matches = [p for p in self.people if p.first_name.lower() == wanted]
        # A first name is only good enough when it is unique
        return matches[0] if len(matches) == 1 else None

    def department_of(self, organizer: str) -> str:
        person = self.find(organizer)
        return person.department if person else UNKNOWN_DEPARTMENT

    def email_of(self, organizer: str) -> str | None:
        person = self.find(organizer)
        return person.email if person else None

    def departments(self) -> list[str]:
        return sorted({p.department for p in self.people})
