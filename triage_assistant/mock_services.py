"""Mock hospital OPD back-end.

Two operations, mirroring what a real HIS (hospital information system) API
would expose:

* check_availability(...)  -> lookup (read-only)
* create_token(...)        -> write; persists to data/bookings.json

Failures are simulated deterministically with `simulate_outage(n)` so that
error handling can be tested and demonstrated.
"""
from __future__ import annotations

import json
import threading
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

from . import config

DAY_ABBR = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
SESSIONS = ("morning", "afternoon")


class ServiceUnavailableError(Exception):
    """The mock OPD system is down (simulated)."""


class SlotFullError(Exception):
    """Capacity ran out between the lookup and the write."""


class UnknownDepartmentError(Exception):
    pass


@dataclass
class Availability:
    department: str
    date: date
    session: str
    available: bool
    reason: str = ""                # ok | past | too_far | closed | full
    remaining: int = 0
    start_time: str = ""
    alternatives: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "department": self.department, "date": self.date.isoformat(), "session": self.session,
            "available": self.available, "reason": self.reason, "remaining": self.remaining,
            "start_time": self.start_time, "alternatives": self.alternatives,
        }


class OPDService:
    def __init__(self, schedule_path=config.OPD_SCHEDULE_PATH, bookings_path: Optional[Path] = None,
                 today_fn=config.today):
        self.schedule = json.loads(open(schedule_path, encoding="utf-8").read())
        self.departments: dict = self.schedule["departments"]
        self.window = self.schedule["booking_window_days"]
        self.minutes_per_patient = self.schedule["minutes_per_patient"]
        self.bookings_path = Path(bookings_path or config.BOOKINGS_PATH)
        self.today_fn = today_fn
        self._outages_remaining = 0
        self._lock = threading.Lock()
        self.call_log: list[dict] = []

    # -- failure injection ---------------------------------------------------
    def simulate_outage(self, calls: int = 1) -> None:
        self._outages_remaining = calls

    def _maybe_fail(self, op: str) -> None:
        if self._outages_remaining > 0:
            self._outages_remaining -= 1
            self.call_log.append({"op": op, "error": "ServiceUnavailable"})
            raise ServiceUnavailableError("OPD scheduling service did not respond (simulated outage)")

    # -- persistence ---------------------------------------------------------
    def _load_bookings(self) -> list[dict]:
        if not self.bookings_path.exists():
            return []
        try:
            return json.loads(self.bookings_path.read_text(encoding="utf-8") or "[]")
        except json.JSONDecodeError:
            return []

    def _save_bookings(self, bookings: list[dict]) -> None:
        self.bookings_path.parent.mkdir(parents=True, exist_ok=True)
        self.bookings_path.write_text(json.dumps(bookings, indent=2), encoding="utf-8")

    # -- queries -------------------------------------------------------------
    def department_info(self, department: str) -> dict:
        if department not in self.departments:
            raise UnknownDepartmentError(department)
        return self.departments[department]

    def opd_days(self, department: str) -> list[str]:
        return self.department_info(department)["days"]

    def _used(self, department: str, d: date, session: str, bookings: list[dict]) -> int:
        info = self.departments[department]
        pre = info.get("prebooked", {}).get(f"{DAY_ABBR[d.weekday()]}-{session}", 0)
        mine = sum(1 for b in bookings if b["department"] == department and b["date"] == d.isoformat()
                   and b["session"] == session and b["status"] == "CONFIRMED")
        return pre + mine

    def _status(self, department: str, d: date, session: str, bookings: list[dict]) -> tuple[str, int]:
        today = self.today_fn()
        info = self.departments[department]
        if d < today:
            return "past", 0
        if d > today + timedelta(days=self.window):
            return "too_far", 0
        if DAY_ABBR[d.weekday()] not in info["days"]:
            return "closed", 0
        remaining = info["sessions"][session]["capacity"] - self._used(department, d, session, bookings)
        if remaining <= 0:
            return "full", 0
        return "ok", remaining

    def _alternatives(self, department: str, after: date, bookings: list[dict], limit: int = 3,
                      exclude: Optional[tuple[date, str]] = None) -> list[dict]:
        out = []
        today = self.today_fn()
        start = max(after, today)
        for offset in range(0, self.window + 1):
            d = start + timedelta(days=offset)
            for session in SESSIONS:
                if exclude and (d, session) == exclude:
                    continue
                status, remaining = self._status(department, d, session, bookings)
                if status == "ok":
                    out.append({"date": d.isoformat(), "session": session, "remaining": remaining,
                                "start_time": self.departments[department]["sessions"][session]["start"]})
                    if len(out) >= limit:
                        return out
        return out

    def check_availability(self, department: str, d: date, session: str) -> Availability:
        self._maybe_fail("check_availability")
        if department not in self.departments:
            raise UnknownDepartmentError(department)
        if session not in SESSIONS:
            raise ValueError(f"unknown session {session}")
        bookings = self._load_bookings()
        status, remaining = self._status(department, d, session, bookings)
        info = self.departments[department]
        result = Availability(department, d, session, status == "ok", status, remaining,
                              info["sessions"][session]["start"])
        if status != "ok":
            result.alternatives = self._alternatives(department, d, bookings, exclude=(d, session))
        self.call_log.append({"op": "check_availability", "args": [department, d.isoformat(), session],
                              "result": status, "remaining": remaining})
        return result

    def create_token(self, *, patient_name: str, age: int, department: str, d: date, session: str,
                     symptoms: list[str], duration: Optional[str] = None, session_id: str = "") -> dict:
        self._maybe_fail("create_token")
        with self._lock:
            bookings = self._load_bookings()
            status, _ = self._status(department, d, session, bookings)
            if status != "ok":
                self.call_log.append({"op": "create_token", "error": f"slot {status}"})
                raise SlotFullError(status)
            info = self.departments[department]
            queue_no = self._used(department, d, session, bookings) + 1
            start = datetime.strptime(info["sessions"][session]["start"], "%H:%M")
            eta = (start + timedelta(minutes=(queue_no - 1) * self.minutes_per_patient)).strftime("%H:%M")
            token_id = f"{info['code']}-{d.strftime('%d%m')}-{session[0].upper()}-{queue_no:03d}"
            token = {
                "token_id": token_id, "status": "CONFIRMED", "patient_name": patient_name, "age": age,
                "department": department, "room": info["room"], "date": d.isoformat(), "session": session,
                "queue_number": queue_no, "estimated_time": eta, "symptoms_reported": symptoms,
                "duration": duration, "session_id": session_id,
                "created_at": datetime.now().isoformat(timespec="seconds"),
            }
            bookings.append(token)
            self._save_bookings(bookings)
        self.call_log.append({"op": "create_token", "result": token_id})
        return token

    def get_token(self, token_id: str) -> Optional[dict]:
        """Read-back used to verify that a write really happened."""
        return next((b for b in self._load_bookings() if b["token_id"] == token_id), None)
