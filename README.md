# Hospital Department Triage Assistant (Group 146)

Conversational AI (S1-26_AIMLCZG521), Assignment 1, Phase I.

A task-oriented conversational assistant for hospital outpatients. It **collects symptoms without diagnosing**, maps them to an OPD department using **fixed, auditable rules**, **escalates emergency keywords**, and **books a mock OPD token** after explicit confirmation. All data is synthetic and the back end is a mock service.

> Not a medical device. It never names a condition or suggests a medicine.

---

## 1. Quick start

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# optional: pin the date so results match the transcripts
export TRIAGE_TODAY=2026-12-03                          # Windows: set TRIAGE_TODAY=2026-12-03

# (a) web chat UI + REST API  ->  open http://localhost:8000
uvicorn triage_assistant.api:app --port 8000

# (b) terminal chat
python -m triage_assistant.cli

# tests (50 tests) and the 11 scripted scenarios / transcripts
pytest
python scripts/run_scenarios.py
```

CLI demo commands: `/state` (dialogue state), `/outage` (next mock call fails), `/bookings`, `/reset`, `/quit`.
In the web UI, the side panel shows the live dialogue state and has *Simulate outage* and *Show bookings* buttons.

Requires Python 3.10+. No API keys are needed. Everything runs offline and is deterministic.

---

## 2. Problem statement

| Item | Description |
|---|---|
| Domain / problem | Hospital outpatient (OPD) front desk. Patients often don't know which department to visit, queue at the wrong counter, or sit in OPD with an emergency. |
| Users | Adult patients and parents or caregivers booking for a family member (synthetic personas). |
| Why conversational | Patients describe symptoms in their own words, often several at once, and change their minds. A guided dialogue collects exactly what is needed and validates it. |
| In scope | Symptom collection, rule-based department routing, emergency escalation, slot lookup, token booking with confirmation, corrections, failure handling. |
| Out of scope | Diagnosis, medicine advice, billing, insurance, lab reports, real patient records, payments. |
| Success criteria | 11/11 scripted scenarios reach the expected final state; 100% of emergency-keyword tests escalate; 0 tokens written without an explicit "yes"; every confirmed token can be read back from the mock store. |

## 3. Use cases (see `tests/scenarios.py` and `transcripts/`)

| ID | Goal | User input / prior context | Expected system action | Success condition |
|---|---|---|---|---|
| UC1 | Book in one go | "headache and dizziness for 3 days, I'm 42" | NLU extracts 3 slots → triage → Neurology → availability lookup → `create_token` | Token booked, Neurology, Fri morning |
| UC2 | Guided multi-turn | "I have fever" | Ask duration → age → confirm dept → date → session → name | Token booked, General Medicine |
| UC3 | **Correction** | Ortho already offered; "actually not back pain, a rash" then "make it Friday instead" | Re-triage → Dermatology, invalidate slot, re-check date | Dermatology on Fri 04 Dec |
| UC4 | Slot full | Dermatology Fri morning (pre-booked) | `check_availability` → full → offer 3 alternatives | Booked on chosen alternative |
| UC5 | Emergency | "severe chest pain and sweating" | Emergency detector → stop, show 112/108 | Stage `emergency`, no token |
| UC6 | Paediatric rule | "my 6 year old son… stomach pain" | Age rule → Paediatrics | Booked in Paediatrics |
| UC7 | Ambiguity | "cough and cold" (3-way tie) | Clarifying question → primary symptom doubles weight | Pulmonology |
| UC8 | Service error | Outage injected before booking | Report failure honestly, nothing booked → retry | Booked after retry |
| NEG1 | Guardrail | "Do I have dengue?", "which medicine?", age 200 | Refuse diagnosis, reject invalid age | No diagnosis, age 45 accepted |
| NEG2 | Invalid dates | "yesterday", Thursday (closed), insurance question | Past/closed detection + alternatives; out-of-scope reply | Valid Fri slot |
| NEG3 | No confirmation | User says "no" then "cancel" | No write | No token stored |

## 4. Architecture

```mermaid
flowchart LR
  U[User: Web UI / CLI] -->|text| API[api.py / cli.py]
  API --> DM[dialogue.py\nDialogueManager]
  DM --> NLU[nlu.py\nnormalise → age → duration →\nsymptoms+negation → date → session → intents]
  DM --> EM[triage.py\nEmergencyDetector]
  DM --> TE[triage.py\nTriageEngine]
  DM <--> ST[(state.py\nDialogueState)]
  DM -->|check_availability / create_token / get_token| SVC[mock_services.py\nOPDService]
  SVC <--> BK[(data/bookings.json)]
  TE --- R1[(data/triage_rules.json)]
  EM --- R2[(data/emergency_rules.json)]
  SVC --- R3[(data/opd_schedule.json)]
  DM --> RESP[responses.py\ntemplates]
  DM --> LOG[(logs/*.jsonl\nturn + state + actions)]
```

**Per-turn pipeline (`DialogueManager.handle`)**
1. NLU parses the message, using `awaiting` (the last question asked) to read bare answers such as "45" or a name.
2. Global commands (reset/quit) and terminal stages (booked/emergency).
3. **Emergency check**, run on every turn against keywords and symptom combinations.
4. **Guardrails**: diagnosis/medicine requests and out-of-scope topics get a fixed reply, then the dialogue continues.
5. **Slot updates and corrections**: negations remove symptoms, "actually …" replaces them, and anything that depended on a change (department, slot check, confirmation) is invalidated and re-checked.
6. yes/no/option answers to the pending question.
7. **Policy** (`_plan`): ask for the next missing slot, call the mock service, or show the summary. A write happens only after an explicit "yes", and success is reported only after reading the token back.

**Dialogue state** (`state.py`): symptoms (canonical names and the user's own words), denied symptoms, duration, age, department and its source (`rules | age_rule | default | user | primary_symptom`), confirmation flags, date, session, slot check result, alternatives, name, token, stage, and awaiting.

**Technology decisions**

| Decision | Choice | Why |
|---|---|---|
| Department mapping | Weighted rules in JSON | Required by the brief ("fixed rules"); explainable and unit-testable; clinicians could edit it without code changes |
| NLU | Rule-based regex and lexicon, negation window, difflib typo matching | Deterministic and offline, no hallucinated symptoms, each extraction is traceable. An LLM extractor is a planned Phase II option |
| Dialogue management | Slot-filling with an explicit `awaiting` and a dependency-invalidation policy | Handles multi-slot messages, corrections and re-checks predictably |
| Back end | Mock `OPDService` with JSON persistence and failure injection | Lookup and write as required; reproducible "full" and "closed" cases; outage demo |
| Interface | FastAPI and a static HTML chat, plus a CLI | Callable API for tests, plus a demo UI with a live state panel |
| Testing | pytest, scripted scenarios with a pinned date | Reproducible expected-versus-actual evidence |

## 5. Repository layout

```
triage_assistant/
  nlu.py            # entity & intent extraction, negation, dates, typo tolerance
  triage.py         # TriageEngine (fixed rules) + EmergencyDetector
  dialogue.py       # DialogueManager: turn loop, corrections, policy, tool calls
  state.py          # DialogueState dataclass
  mock_services.py  # OPDService: check_availability, create_token, get_token, simulate_outage
  responses.py      # all user-facing wording (safety phrasing lives here)
  api.py, cli.py, static/index.html, config.py
data/               # triage_rules.json, emergency_rules.json, opd_schedule.json (synthetic)
tests/              # 50 tests incl. 11 end-to-end scenarios (scenarios.py)
scripts/run_scenarios.py   # writes transcripts/*.md and results.json
transcripts/        # generated conversation transcripts for the report
docs/               # screenshots
```

## 6. Suggested four-member module split (D5)

| Member | Module | Files / functions |
|---|---|---|
| 1 | NLU and entity extraction | `nlu.py` (`NLU.parse`, `_extract_symptoms`, `is_negated`, `_extract_date`), `tests/test_nlu.py` |
| 2 | Triage rules and emergency escalation | `triage.py`, `data/triage_rules.json`, `data/emergency_rules.json`, `tests/test_triage_rules.py` |
| 3 | Dialogue manager, state and corrections | `dialogue.py`, `state.py`, `responses.py`, `tests/test_dialogue.py` |
| 4 | Mock OPD service, API/UI, scenario runner | `mock_services.py`, `api.py`, `cli.py`, `static/`, `scripts/run_scenarios.py`, `tests/test_mock_service.py`, `tests/test_api.py` |

Each member should commit their own module from their own GitHub account so the history matches the contribution matrix. Tag the submission with `git tag assignment-1`.

## 7. Known limitations

- Rule-based NLU only recognises listed symptom phrases; unusual wording ("my tummy feels funny") falls back to a clarifying question or General Medicine.
- Negation uses a 4-word window within a clause, so complex sentences can be misread.
- Emergency keywords can give false positives (e.g. "fainted last year"), which is a deliberate safety-first trade-off. Mental-health phrases always escalate.
- English only. Dates use Indian dd/mm order. "next Monday" means the nearest upcoming Monday.
- Sessions are stored in memory in the API process; bookings persist to a JSON file with no concurrency beyond a process-level lock.
- There is no rescheduling or cancellation of an already confirmed token (planned for Phase II).

## 8. Phase II extension ideas (not implemented)

LLM-based extraction behind the same `NLUResult` interface with rule validation, multilingual input (Hindi/Kannada), reschedule/cancel tools, persistent sessions (SQLite), retrieval of department FAQs with citations, evaluation dashboards, red-team tests for the guardrails, and AgentOps logging.

## 9. Data, safety and AI assistance

All patients, schedules and bookings are synthetic. No credentials or personal data are stored. Emergency numbers shown: 112 (national emergency), 108 (ambulance), 14416 (Tele-MANAS mental-health helpline).
**AI assistance:** parts of this codebase were drafted with an AI assistant. Disclose this in your report, and make sure each member reviews, understands and can explain and modify the module they own.
