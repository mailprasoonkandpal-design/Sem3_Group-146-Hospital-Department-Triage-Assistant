"""Central configuration: file paths and the 'today' clock.

TRIAGE_TODAY (YYYY-MM-DD) pins the date so tests and transcripts are reproducible.
"""
from __future__ import annotations

import os
from datetime import date
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("TRIAGE_DATA_DIR", ROOT_DIR / "data"))
LOG_DIR = Path(os.getenv("TRIAGE_LOG_DIR", ROOT_DIR / "logs"))

TRIAGE_RULES_PATH = DATA_DIR / "triage_rules.json"
EMERGENCY_RULES_PATH = DATA_DIR / "emergency_rules.json"
OPD_SCHEDULE_PATH = DATA_DIR / "opd_schedule.json"
BOOKINGS_PATH = Path(os.getenv("TRIAGE_BOOKINGS_PATH", DATA_DIR / "bookings.json"))


def today() -> date:
    """Return the reference date (overridable for reproducible runs)."""
    pinned = os.getenv("TRIAGE_TODAY")
    if pinned:
        return date.fromisoformat(pinned)
    return date.today()
