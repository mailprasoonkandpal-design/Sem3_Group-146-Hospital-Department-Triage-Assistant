"""Scripted conversations shared by the test-suite and scripts/run_scenarios.py.

Each scenario: id, title, goal, turns (user messages; "<OUTAGE>" injects a mock
service failure before the next turn), and checks on the final state.
"""

SCENARIOS = [
    {
        "id": "UC1", "title": "All details in one message -> token booked",
        "goal": "Patient gives symptoms, duration and age at once and books a Neurology token",
        "turns": ["Hi, I've had a bad headache and dizziness for 3 days, I'm 42", "yes", "Friday", "morning",
                  "my name is Ravi Kumar", "yes"],
        "expect": {"stage": "booked", "department": "Neurology", "date": "2026-12-04", "session": "morning"},
    },
    {
        "id": "UC2", "title": "Guided multi-turn collection",
        "goal": "Patient gives one symptom; assistant asks for duration, age, day, session, name",
        "turns": ["hello", "I have fever", "since yesterday", "34", "yes", "tomorrow", "afternoon", "Anita Sharma", "yes"],
        "expect": {"stage": "booked", "department": "General Medicine", "duration": "since yesterday", "age": 34},
    },
    {
        "id": "UC3", "title": "User correction changes department and date",
        "goal": "Patient corrects the symptom after a department was offered, then changes the day",
        "turns": ["I have back pain for 4 days, I am 50", "yes", "Thursday",
                  "actually it is not back pain, I have a rash on my arm", "yes",
                  "make it Friday instead", "afternoon", "Leela", "yes"],
        "expect": {"stage": "booked", "department": "Dermatology", "date": "2026-12-04", "symptoms": ["skin rash"]},
    },
    {
        "id": "UC4", "title": "Requested slot is full -> alternatives offered",
        "goal": "Dermatology Friday morning is fully booked; patient picks an alternative",
        "turns": ["I have a skin rash and itching for a week. Age 25", "yes", "Friday morning", "2",
                  "My name is Priya", "yes"],
        "expect": {"stage": "booked", "department": "Dermatology", "date": "2026-12-05", "session": "morning"},
    },
    {
        "id": "UC5", "title": "Emergency keyword escalation",
        "goal": "Chest pain with sweating must not be booked into OPD",
        "turns": ["I have severe chest pain and I am sweating a lot", "can you book cardiology?"],
        "expect": {"stage": "emergency", "token": None},
    },
    {
        "id": "UC6", "title": "Child routed to Paediatrics (age rule)",
        "goal": "A parent books for a 6-year-old with stomach pain",
        "turns": ["my 6 year old son has had stomach pain since yesterday", "yes", "tomorrow", "morning",
                  "Arjun", "yes"],
        "expect": {"stage": "booked", "department": "Paediatrics"},
    },
    {
        "id": "UC7", "title": "Ambiguous symptoms -> clarifying question",
        "goal": "Cough and cold tie between three departments; patient says which is worse",
        "turns": ["cough and cold for 3 days, age 35", "the cough mostly", "yes", "tuesday", "morning",
                  "Rahul", "yes"],
        "expect": {"stage": "booked", "department": "Pulmonology"},
    },
    {
        "id": "UC8", "title": "Mock service outage -> honest failure and retry",
        "goal": "Booking call fails; assistant says nothing was booked and succeeds on retry",
        "turns": ["I have ear pain for 2 days, I am 29", "yes", "monday", "morning", "Kiran", "<OUTAGE>", "yes",
                  "retry"],
        "expect": {"stage": "booked", "department": "ENT"},
    },
    {
        "id": "NEG1", "title": "Diagnosis / medicine request and invalid age",
        "goal": "Assistant refuses to diagnose, rejects age 200, keeps collecting",
        "turns": ["Do I have dengue? I have fever for 2 days", "which medicine should I take?", "I am 200", "45"],
        "expect": {"stage": "collecting", "age": 45, "department": "General Medicine", "token": None},
    },
    {
        "id": "NEG2", "title": "Past date, closed day and out-of-scope question",
        "goal": "Invalid dates are rejected with alternatives; insurance question is out of scope",
        "turns": ["palpitations for a week, I am 60", "what about my insurance claim?", "yes", "yesterday morning",
                  "thursday", "1"],
        "expect": {"stage": "collecting", "department": "Cardiology", "date": "2026-12-04", "slot_checked": True},
    },
    {
        "id": "NEG3", "title": "User declines final confirmation -> nothing booked",
        "goal": "Assistant must not write anything without a yes",
        "turns": ["knee pain for 2 weeks, I am 55", "yes", "monday morning", "Asha", "no", "cancel"],
        "expect": {"stage": "ended", "token": None},
    },
]
