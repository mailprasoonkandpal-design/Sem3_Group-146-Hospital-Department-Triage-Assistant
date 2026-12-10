"""Dialogue manager: the turn loop that ties NLU, triage rules, state and the mock OPD service together.

Each turn:
  1. parse the message (NLU)
  2. global commands (reset / quit) and terminal stages (booked / emergency)
  3. emergency check  -> escalate and stop
  4. guardrails       -> refuse diagnosis / out-of-scope, then continue
  5. apply slot updates and corrections, re-checking anything that depended on them
  6. interpret yes / no / option answers to the last question
  7. plan the next step: ask for the next missing detail, call a mock service, or confirm
"""
"""Assignment 1 -Prasoon """
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from . import config
from . import responses as R
from .mock_services import OPDService, ServiceUnavailableError, SlotFullError
from .nlu import NLU, NLUResult
from .state import DialogueState
from .triage import EmergencyDetector, TriageEngine


@dataclass
class TurnRecord:
    turn: int
    user: str
    bot: str
    nlu: dict
    actions: list[dict] = field(default_factory=list)


class DialogueManager:
    def __init__(self, service: Optional[OPDService] = None, nlu: Optional[NLU] = None,
                 engine: Optional[TriageEngine] = None, detector: Optional[EmergencyDetector] = None,
                 today_fn=config.today, log_dir: Optional[Path] = None):
        self.today_fn = today_fn
        self.nlu = nlu or NLU()
        self.engine = engine or TriageEngine()
        self.detector = detector or EmergencyDetector()
        self.service = service or OPDService(today_fn=today_fn)
        self.state = DialogueState()
        self.history: list[TurnRecord] = []
        self.log_dir = log_dir
        self._actions: list[dict] = []

    # ------------------------------------------------------------------ API
    def greet(self) -> str:
        self.state.awaiting = "symptoms"
        return R.GREETING

    def handle(self, user_text: str) -> str:
        self.state.turn += 1
        self._actions = []
        nlu = self.nlu.parse(user_text, today=self.today_fn(), awaiting=self.state.awaiting)
        reply = self._turn(nlu)
        record = TurnRecord(self.state.turn, user_text, reply, nlu.summary(), self._actions)
        self.history.append(record)
        self._log(record)
        return reply

    # --------------------------------------------------------------- turn
    def _turn(self, nlu: NLUResult) -> str:
        s = self.state

        if "reset" in nlu.intents:
            self.state = DialogueState(session_id=s.session_id)
            self.state.awaiting = "symptoms"
            return "Okay, let's start over. " + R.ASK_SYMPTOMS

        if s.stage == "emergency":
            return R.EMERGENCY_REPEAT
        if s.stage == "booked":
            if "thanks" in nlu.intents or "quit" in nlu.intents:
                return f"You're welcome. Your token {s.token['token_id']} is confirmed. Take care!"
            return (f"Your token {s.token['token_id']} is already booked for {s.department}. "
                    "Say 'new booking' to book another token.")
        if s.stage == "ended":
            return "This conversation has ended. Say 'start over' to begin again."

        if "quit" in nlu.intents and not nlu.has_slot_values():
            s.stage = "ended"
            return "Okay, I've stopped here. Nothing has been booked. Take care!"

        # --- 3. emergency escalation (checked on every turn) ---
        candidate_symptoms = list(dict.fromkeys(s.symptoms + nlu.symptoms))
        candidate_symptoms = [x for x in candidate_symptoms if x not in nlu.negated_symptoms]
        emergency = self.detector.check(nlu.text, candidate_symptoms)
        if emergency:
            s.stage = "emergency"
            s.emergency_trigger = emergency.trigger
            s.symptoms = candidate_symptoms
            self._action("emergency_escalation", {"trigger": emergency.trigger, "category": emergency.category})
            if emergency.category == "mental_health":
                return R.EMERGENCY_MENTAL_HEALTH
            return R.EMERGENCY_MEDICAL.format(trigger=emergency.trigger)

        parts: list[str] = []

        # --- 4. guardrails ---
        if "diagnosis_request" in nlu.intents:
            parts.append(R.NO_DIAGNOSIS)
            self._action("guardrail", {"type": "diagnosis_request"})
        elif "out_of_scope" in nlu.intents:
            parts.append(R.OUT_OF_SCOPE)
            self._action("guardrail", {"type": "out_of_scope"})

        # --- 5. updates & corrections ---
        changed = self._apply_updates(nlu, parts)

        # --- 6. answers to the pending question ---
        if not changed:
            stop = self._handle_answer(nlu, parts)
            if stop:
                return "\n".join(parts)

        # --- 7. next step ---
        nxt = self._plan()
        if nxt:
            parts.append(nxt)
        return "\n".join(p for p in parts if p)

    # ------------------------------------------------------- slot updates
    def _apply_updates(self, nlu: NLUResult, parts: list[str]) -> bool:
        s = self.state
        changed = False
        before_symptoms = list(s.symptoms)
        before_age = s.age

        # symptoms: negations remove, corrections replace, otherwise add
        for neg in nlu.negated_symptoms:
            if neg in s.symptoms:
                s.symptoms.remove(neg)
            if neg not in s.denied_symptoms:
                s.denied_symptoms.append(neg)
        for canonical, label in nlu.labels.items():
            if canonical in nlu.symptoms:
                s.symptom_labels[canonical] = label
        if nlu.symptoms:
            replace = nlu.is_correction and not nlu.is_additive and bool(s.symptoms)
            if replace:
                s.symptoms = list(nlu.symptoms)
            else:
                for sym in nlu.symptoms:
                    if sym not in s.symptoms:
                        s.symptoms.append(sym)
            s.denied_symptoms = [d for d in s.denied_symptoms if d not in nlu.symptoms]
            if s.awaiting == "clarify_department":
                s.primary_symptom = nlu.symptoms[0]
                changed = True
        symptoms_changed = s.symptoms != before_symptoms
        if nlu.fuzzy_matches:
            self._action("fuzzy_match", nlu.fuzzy_matches)

        # age
        if nlu.age_invalid:
            parts.append(f"Hmm, {nlu.age_invalid}. Please give the age in years (0-120).")
        elif nlu.age is not None and nlu.age != s.age:
            s.age = nlu.age
        age_changed = s.age != before_age

        if nlu.duration and nlu.duration != s.duration:
            s.duration = nlu.duration
            changed = True
        if nlu.name and nlu.name != s.patient_name:
            s.patient_name = nlu.name
            changed = True

        # explicit department choice
        choosing = s.awaiting in ("clarify_department", "choose_department", "confirm_department")
        if nlu.departments and choosing:
            dept = nlu.departments[0]
            self._set_department(dept, "user", "you chose this department")
            s.department_confirmed = True
            s.department_rejected = False
            changed = True
        elif nlu.choice and s.awaiting == "clarify_department" and 1 <= nlu.choice <= len(s.ambiguous_options):
            self._set_department(s.ambiguous_options[nlu.choice - 1], "user", "you chose this department")
            s.department_confirmed = True
            changed = True

        # re-triage when anything the department depends on has changed
        if (symptoms_changed or age_changed or s.primary_symptom and s.awaiting == "clarify_department") \
                and s.department_source != "user":
            changed = True
            if s.department is not None or s.ambiguous_options:
                old = s.department
                self._retriage()
                if s.department and old and s.department != old:
                    parts.append(R.department_changed(old, s.department))
                    self._action("retriage", {"from": old, "to": s.department})
                elif s.department and old == s.department and symptoms_changed:
                    parts.append(f"Noted: symptoms are now {R.list_symptoms(s.symptom_display())}. "
                                 f"The department is still {s.department}.")
        elif symptoms_changed or age_changed:
            changed = True
            if s.department_source == "user" and symptoms_changed:
                parts.append(f"Noted: symptoms are now {R.list_symptoms(s.symptom_display())}. "
                             f"You chose {s.department}, so I've kept it.")

        # date / session (including picking an offered alternative)
        new_date, new_session = nlu.date, nlu.session
        if nlu.choice and s.awaiting == "pick_alternative" and 1 <= nlu.choice <= len(s.alternatives):
            alt = s.alternatives[nlu.choice - 1]
            from datetime import date as _d
            new_date, new_session = _d.fromisoformat(alt["date"]), alt["session"]
        if nlu.date_error:
            parts.append(f"Sorry, {nlu.date_error}. Please give another date.")
        date_changed = False
        if new_date and new_date.isoformat() != s.date:
            if s.date and s.slot_checked:
                parts.append(f"Okay, changing the date to {R.fmt_date(new_date)}. Let me re-check availability.")
            elif s.date:
                parts.append(f"Okay, changing the date to {R.fmt_date(new_date)}.")
            s.date = new_date.isoformat()
            date_changed = True
        if new_session and new_session != s.session:
            if s.session and s.slot_checked and not date_changed:
                parts.append(f"Okay, switching to the {new_session} session. Let me re-check availability.")
            s.session = new_session
            date_changed = True
        if date_changed:
            s.invalidate_slot()
            changed = True

        return changed

    def _set_department(self, dept: str, source: str, reason: str) -> None:
        s = self.state
        if dept != s.department:
            s.invalidate_slot()
        s.department, s.department_source, s.department_reason = dept, source, reason
        s.ambiguous_options = []

    def _retriage(self) -> None:
        s = self.state
        result = self.engine.triage(s.symptoms, s.age, s.primary_symptom, s.symptom_labels)
        self._action("triage", {"symptoms": s.symptoms, "age": s.age, "result": result.department,
                                "options": result.ambiguous_options, "trace": result.trace})
        if result.is_ambiguous:
            s.department = None
            s.ambiguous_options = result.ambiguous_options
            s.department_confirmed = False
            s.invalidate_slot()
            return
        if result.department != s.department:
            s.department_confirmed = False
            s.department_rejected = False
            s.invalidate_slot()
        s.department, s.department_source, s.department_reason = result.department, result.source, result.reason
        s.ambiguous_options = []

    # ------------------------------------------------ yes / no / choices
    def _handle_answer(self, nlu: NLUResult, parts: list[str]) -> bool:
        """Interpret a reply to the pending question. Returns True to end the turn here."""
        s = self.state
        yes, no = "affirm" in nlu.intents, "deny" in nlu.intents

        if s.awaiting == "confirm_department":
            if yes:
                s.department_confirmed = True
                return False
            if no:
                s.department_rejected = True
                return False
        elif s.awaiting == "confirm_booking":
            if yes:
                s.booking_requested = True
                return False
            if no:
                s.awaiting = "what_to_change"
                parts.append("No problem, nothing has been booked. What would you like to change? "
                             "(department, date, session or name), or say 'cancel' to stop.")
                return True
        elif s.awaiting == "pick_alternative":
            if yes and s.alternatives:
                from datetime import date as _d
                alt = s.alternatives[0]
                s.date, s.session = _d.fromisoformat(alt["date"]).isoformat(), alt["session"]
                s.invalidate_slot()
                return False
            if no:
                s.date, s.session = None, None
                s.alternatives = []
                return False
        elif s.awaiting == "choose_department" and yes and s.department:
            s.department_confirmed, s.department_rejected = True, False
            return False
        elif s.awaiting == "retry":
            return False  # plan() simply retries the pending service call
        elif s.awaiting == "what_to_change" and (yes or no):
            parts.append("Tell me what to change (e.g. 'make it Saturday', 'afternoon instead', "
                         "'my name is ...'), or say 'cancel'.")
            return True

        if s.awaiting == "symptoms" and not nlu.symptoms:
            if "greet" in nlu.intents and not parts:
                parts.append("Hello!")
            elif not ({"diagnosis_request", "out_of_scope"} & nlu.intents):
                s.vague_count += 1
            return False

        if not nlu.has_slot_values() and not nlu.intents and s.awaiting and not parts:
            parts.append(R.NOT_UNDERSTOOD)
        return False

    # ------------------------------------------------------------- policy
    def _plan(self) -> str:
        s = self.state

        if not s.symptoms and s.department is None:
            if s.vague_count >= 2:
                self._set_department(self.engine.default_department, "default",
                                     "I couldn't match a specific symptom rule, so the General Medicine OPD "
                                     "is the safe default; the doctor there can refer you on")
                s.duration = s.duration or "not specified"
            else:
                s.awaiting = "symptoms"
                return R.ASK_SYMPTOMS_VAGUE if s.vague_count else R.ASK_SYMPTOMS

        if s.duration is None:
            s.awaiting = "duration"
            return R.ASK_DURATION.format(symptoms=R.list_symptoms(s.symptom_display()))

        if s.age is None:
            s.awaiting = "age"
            return R.ASK_AGE

        if s.department is None:
            self._retriage()
            if s.department is None:
                s.awaiting = "clarify_department"
                return R.ask_clarify(s.ambiguous_options, s.symptom_display())

        info = self.service.department_info(s.department)
        if not s.department_confirmed:
            if s.department_rejected:
                s.awaiting = "choose_department"
                return R.ask_choose_department(self.engine.departments)
            s.awaiting = "confirm_department"
            return R.ask_department_confirm(s.department, s.department_reason, info["room"], info["days"])

        if s.date is None:
            s.awaiting = "date"
            return R.ask_date(s.department, info["days"])

        if s.session is None:
            s.awaiting = "session"
            return R.ASK_SESSION.format(morning=info["sessions"]["morning"]["start"],
                                        afternoon=info["sessions"]["afternoon"]["start"])

        if not s.slot_checked:
            try:
                avail = self.service.check_availability(s.department, s.date_obj, s.session)
            except ServiceUnavailableError:
                self._action("check_availability", {"error": "ServiceUnavailable"})
                s.awaiting = "retry"
                return R.service_error("check availability")
            self._action("check_availability", avail.to_dict())
            if not avail.available:
                s.alternatives = avail.alternatives
                s.awaiting = "pick_alternative"
                return R.slot_unavailable(s.department, s.date_obj, s.session, avail.reason,
                                          avail.alternatives, info["days"])
            s.slot_checked = True
            s.slot_info = avail.to_dict()
            s.alternatives = []

        if not s.patient_name:
            s.awaiting = "name"
            return R.ASK_NAME

        if not s.booking_requested:
            s.awaiting = "confirm_booking"
            return R.booking_summary(s, info["room"])

        # write action: only after explicit confirmation
        try:
            token = self.service.create_token(
                patient_name=s.patient_name, age=s.age, department=s.department, d=s.date_obj,
                session=s.session, symptoms=s.symptoms, duration=s.duration, session_id=s.session_id)
        except ServiceUnavailableError:
            self._action("create_token", {"error": "ServiceUnavailable"})
            s.awaiting = "retry"
            return R.service_error("create the token")
        except SlotFullError:
            self._action("create_token", {"error": "SlotFull"})
            s.invalidate_slot()
            return "That slot was just taken by someone else. " + self._plan()

        # verify the write really happened before claiming success
        stored = self.service.get_token(token["token_id"])
        self._action("create_token", {"token_id": token["token_id"], "verified": stored is not None})
        if stored is None:
            s.awaiting = "retry"
            return R.service_error("confirm the token was saved")
        s.token = stored
        s.stage = "booked"
        s.awaiting = None
        return R.booking_confirmed(stored)

    # ---------------------------------------------------------- utilities
    def _action(self, name: str, payload: dict) -> None:
        self._actions.append({"action": name, **payload})

    def _log(self, record: TurnRecord) -> None:
        if not self.log_dir:
            return
        self.log_dir.mkdir(parents=True, exist_ok=True)
        path = self.log_dir / f"session_{self.state.session_id}.jsonl"
        entry = {"ts": datetime.now().isoformat(timespec="seconds"), **record.__dict__,
                 "state": self.state.snapshot()}
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, default=str) + "\n")
