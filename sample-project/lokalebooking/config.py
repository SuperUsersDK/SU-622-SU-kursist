"""Settings that can be changed without touching the code.

Everything here can be overridden with an environment variable, so the tests
and the CLI can point at another data folder.
"""

import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    env_file: Path
    company_name: str
    calendar_domain: str


def load_settings() -> Settings:
    data_dir = os.environ.get("LOKALEBOOKING_DATA_DIR")
    return Settings(
        data_dir=Path(data_dir) if data_dir else PROJECT_DIR / "data",
        env_file=PROJECT_DIR / ".env",
        company_name=os.environ.get("LOKALEBOOKING_COMPANY", "Example A/S"),
        calendar_domain=os.environ.get("LOKALEBOOKING_CALENDAR_DOMAIN", "booking.example.invalid"),
    )
