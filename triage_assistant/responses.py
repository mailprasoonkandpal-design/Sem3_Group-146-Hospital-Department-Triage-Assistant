"""Response templates. Kept separate so wording can be reviewed in one place.

Safety wording rule: the assistant routes to a department; it never names a
condition, never suggests a medicine, and always says the routing is not a
diagnosis.
"""
from __future__ import annotations

from datetime import date
from typing import Optional

GREETING = (
    "Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, "
    "and I'll suggest the right department and book an OPD token for you.\n"
    "(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)"
)

NO_DIAGNOSIS = (
    "I can't diagnose conditions or recommend medicines; only a doctor can do that after examining you. "
    "What I can do is send you to the right OPD department and book a token."
)

OUT_OF_SCOPE = (
    "That's outside what I can help with. I only handle symptom-based department triage and OPD token booking. "
    "For billing, insurance, reports or other services, please contact the hospital front desk."
)

NOT_UNDERSTOOD = "Sorry, I didn't quite get that."

EMERGENCY_MEDICAL = (
    "⚠️ What you've described ({trigger}) may be a medical emergency. I can't book a regular OPD token for this.\n"
    "• Go to the hospital Emergency department (Ground Floor, Block A) right now, or\n"
    "• Call 112 (emergency) or 108 (ambulance).\n"
    "If someone is with you, ask them to help you get there. Don't wait for an OPD appointment."
)

EMERGENCY_MENTAL_HEALTH = (
    "⚠️ I'm really sorry you're going through this. I can't book an OPD token for this, but you deserve help right now.\n"
    "• Call Tele-MANAS on 14416 (free, 24x7), or 112 if you are in immediate danger.\n"
    "• Or go to the hospital Emergency department (Ground Floor, Block A).\n"
    "If you can, please tell someone you trust who can stay with you."
)

EMERGENCY_REPEAT = (
    "This conversation was flagged as a possible emergency, so I won't book an OPD token. "
    "Please go to the Emergency department or call 112 / 108. Say 'start over' if this was a mistake."
)

ASK_SYMPTOMS = "What symptoms are you having? You can describe several at once, e.g. 'fever and cough for 3 days'."
ASK_SYMPTOMS_VAGUE = (
    "I need a bit more detail to pick the right department. Where is the problem, or what do you feel? "
    "For example: headache, stomach pain, rash, knee pain, cough, fever."
)
ASK_DURATION = "How long have you had {symptoms}? (e.g. '2 days', 'since yesterday', 'a week')"
ASK_AGE = "How old is the patient?"
ASK_NAME = "Almost done. What name should I put on the token?"
ASK_SESSION = "Morning ({morning}) or afternoon ({afternoon}) session?"


def fmt_date(d: date) -> str:
    return d.strftime("%a %d %b %Y")


def list_symptoms(symptoms: list[str]) -> str:
    if not symptoms:
        return "these symptoms"
    if len(symptoms) == 1:
        return symptoms[0]
    return ", ".join(symptoms[:-1]) + " and " + symptoms[-1]


def ask_department_confirm(dept: str, reason: str, room: str, days: list[str]) -> str:
    return (
        f"Based on what you've told me, {reason}. I suggest the **{dept} OPD** ({room}; OPD days: {', '.join(days)}).\n"
        f"This is a routing suggestion, not a diagnosis. Shall I book a token in {dept}?"
    )


def ask_clarify(options: list[str], symptoms: list[str]) -> str:
    opts = "\n".join(f"  {i}. {o}" for i, o in enumerate(options, 1))
    return (
        f"Your symptoms ({list_symptoms(symptoms)}) match more than one department equally:\n{opts}\n"
        "Which symptom is bothering you the most? Or pick a department by number."
    )


def ask_choose_department(departments: list[str]) -> str:
    return ("No problem. Which department would you prefer? Options: " + ", ".join(departments) +
            ". Or tell me more about your symptoms and I'll re-check.")


def ask_date(dept: str, days: list[str]) -> str:
    return f"{dept} OPD runs on {', '.join(days)}. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')"


def slot_unavailable(dept: str, d: date, session: str, reason: str, alternatives: list[dict], days: list[str]) -> str:
    why = {
        "past": f"{fmt_date(d)} is in the past",
        "too_far": f"{fmt_date(d)} is beyond the 14-day booking window",
        "closed": f"{dept} OPD doesn't run on {d.strftime('%A')}s (OPD days: {', '.join(days)})",
        "full": f"the {session} session on {fmt_date(d)} is fully booked",
    }.get(reason, "that slot isn't available")
    if not alternatives:
        return f"Sorry, {why}, and I couldn't find another free slot in the next 14 days. Please contact the front desk."
    opts = "\n".join(
        f"  {i}. {fmt_date(date.fromisoformat(a['date']))}, {a['session']} (from {a['start_time']}, {a['remaining']} tokens left)"
        for i, a in enumerate(alternatives, 1)
    )
    return f"Sorry, {why}. The nearest available slots are:\n{opts}\nReply with an option number or another day."


def booking_summary(state, room: str) -> str:
    return (
        "Please review before I book:\n"
        f"  • Patient: {state.patient_name} (age {state.age})\n"
        f"  • Symptoms reported: {list_symptoms(state.symptom_display()) if state.symptoms else 'not specified'}"
        f"{f' ({state.duration})' if state.duration else ''}\n"
        f"  • Department: {state.department} ({room})\n"
        f"  • Date & session: {fmt_date(state.date_obj)}, {state.session} (from {state.slot_info.get('start_time', '')})\n"
        "Shall I confirm this token? (yes / no)"
    )


def booking_confirmed(token: dict) -> str:
    d = date.fromisoformat(token["date"])
    return (
        f"✅ Your OPD token is booked. The booking system returned:\n"
        f"  • Token ID: {token['token_id']}\n"
        f"  • Patient: {token['patient_name']} (age {token['age']})\n"
        f"  • Department: {token['department']}, {token['room']}\n"
        f"  • Date: {fmt_date(d)}, {token['session']} session\n"
        f"  • Queue number: {token['queue_number']} (estimated time {token['estimated_time']})\n"
        "Please arrive 15 minutes early with a photo ID and any previous prescriptions or reports. "
        "If your symptoms get suddenly worse before then, go to the Emergency department."
    )


def service_error(action: str) -> str:
    return (f"Sorry, the hospital's booking system isn't responding right now, so I couldn't {action}. "
            "Nothing has been booked. Say 'retry' to try again.")


def department_changed(old: Optional[str], new: str) -> str:
    return f"Got it, I've updated your symptoms. Under the triage rules that changes the department from {old} to {new}."
