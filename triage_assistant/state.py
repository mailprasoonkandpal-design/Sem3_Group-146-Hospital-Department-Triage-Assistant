"""Dialogue state: everything the assistant knows about the current conversation."""
"""Assignment 1 -Prasoon """
from __future__ import annotations

import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import date
from typing import Optional


@dataclass
class DialogueState:
    session_id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    stage: str = "collecting"            # collecting | booked | emergency | ended
    awaiting: Optional[str] = None       # what the last bot question asked for

    # patient-reported details
    symptoms: list[str] = field(default_factory=list)
    symptom_labels: dict = field(default_factory=dict)  # canonical -> words the user used
    denied_symptoms: list[str] = field(default_factory=list)
    primary_symptom: Optional[str] = None
    duration: Optional[str] = None
    age: Optional[int] = None
    patient_name: Optional[str] = None
    vague_count: int = 0

    # triage
    department: Optional[str] = None
    department_source: Optional[str] = None   # rules | age_rule | default | user | primary_symptom
    department_reason: str = ""
    department_confirmed: bool = False
    department_rejected: bool = False
    ambiguous_options: list[str] = field(default_factory=list)

    # booking
    date: Optional[str] = None                # ISO date
    session: Optional[str] = None             # morning | afternoon
    slot_checked: bool = False
    slot_info: dict = field(default_factory=dict)
    alternatives: list[dict] = field(default_factory=list)
    booking_requested: bool = False
    token: Optional[dict] = None

    emergency_trigger: Optional[str] = None
    turn: int = 0

    @property
    def date_obj(self) -> Optional[date]:
        return date.fromisoformat(self.date) if self.date else None

    def symptom_display(self, symptoms=None) -> list[str]:
        return [self.symptom_labels.get(x, x) for x in (self.symptoms if symptoms is None else symptoms)]

    def invalidate_slot(self) -> None:
        """Anything that depends on department/date/session must be re-checked."""
        self.slot_checked = False
        self.slot_info = {}
        self.booking_requested = False

    def snapshot(self) -> dict:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.snapshot(), indent=2, default=str)
