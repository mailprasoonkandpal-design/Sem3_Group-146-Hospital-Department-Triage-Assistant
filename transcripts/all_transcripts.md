# Conversation transcripts (Group 146 — Hospital Department Triage Assistant)

## UC1: All details in one message -> token booked

**Goal:** Patient gives symptoms, duration and age at once and books a Neurology token  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** Hi, I've had a bad headache and dizziness for 3 days, I'm 42

> _system actions: triage→Neurology_

**Bot:** Based on what you've told me, your symptoms (headache, dizziness) map to Neurology under the hospital's triage rules. I suggest the **Neurology OPD** (Block B, Room 301; OPD days: Tue, Fri).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Neurology?

**User:** yes

**Bot:** Neurology OPD runs on Tue, Fri. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** Friday

**Bot:** Morning (10:00) or afternoon (14:00) session?

**User:** morning

> _system actions: check_availability→ok_

**Bot:** Almost done. What name should I put on the token?

**User:** my name is Ravi Kumar

**Bot:** Please review before I book:  
  • Patient: Ravi Kumar (age 42)  
  • Symptoms reported: headache and dizziness (3 days)  
  • Department: Neurology (Block B, Room 301)  
  • Date & session: Fri 04 Dec 2026, morning (from 10:00)  
Shall I confirm this token? (yes / no)

**User:** yes

> _system actions: create_token→NEU-0412-M-001_

**Bot:** ✅ Your OPD token is booked. The booking system returned:  
  • Token ID: NEU-0412-M-001  
  • Patient: Ravi Kumar (age 42)  
  • Department: Neurology, Block B, Room 301  
  • Date: Fri 04 Dec 2026, morning session  
  • Queue number: 1 (estimated time 10:00)  
Please arrive 15 minutes early with a photo ID and any previous prescriptions or reports. If your symptoms get suddenly worse before then, go to the Emergency department.

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | booked | booked | PASS |
| department | Neurology | Neurology | PASS |
| date | 2026-12-04 | 2026-12-04 | PASS |
| session | morning | morning | PASS |

Token stored by mock service: `NEU-0412-M-001`

---

## UC2: Guided multi-turn collection

**Goal:** Patient gives one symptom; assistant asks for duration, age, day, session, name  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** hello

**Bot:** Hello!  
What symptoms are you having? You can describe several at once, e.g. 'fever and cough for 3 days'.

**User:** I have fever

**Bot:** How long have you had fever? (e.g. '2 days', 'since yesterday', 'a week')

**User:** since yesterday

**Bot:** How old is the patient?

**User:** 34

> _system actions: triage→General Medicine_

**Bot:** Based on what you've told me, your symptoms (fever) map to General Medicine under the hospital's triage rules. I suggest the **General Medicine OPD** (Block A, Room 101; OPD days: Mon, Tue, Wed, Thu, Fri, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in General Medicine?

**User:** yes

**Bot:** General Medicine OPD runs on Mon, Tue, Wed, Thu, Fri, Sat. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** tomorrow

**Bot:** Morning (09:00) or afternoon (14:00) session?

**User:** afternoon

> _system actions: check_availability→ok_

**Bot:** Almost done. What name should I put on the token?

**User:** Anita Sharma

**Bot:** Please review before I book:  
  • Patient: Anita Sharma (age 34)  
  • Symptoms reported: fever (since yesterday)  
  • Department: General Medicine (Block A, Room 101)  
  • Date & session: Fri 04 Dec 2026, afternoon (from 14:00)  
Shall I confirm this token? (yes / no)

**User:** yes

> _system actions: create_token→GEN-0412-A-001_

**Bot:** ✅ Your OPD token is booked. The booking system returned:  
  • Token ID: GEN-0412-A-001  
  • Patient: Anita Sharma (age 34)  
  • Department: General Medicine, Block A, Room 101  
  • Date: Fri 04 Dec 2026, afternoon session  
  • Queue number: 1 (estimated time 14:00)  
Please arrive 15 minutes early with a photo ID and any previous prescriptions or reports. If your symptoms get suddenly worse before then, go to the Emergency department.

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | booked | booked | PASS |
| department | General Medicine | General Medicine | PASS |
| duration | since yesterday | since yesterday | PASS |
| age | 34 | 34 | PASS |

Token stored by mock service: `GEN-0412-A-001`

---

## UC3: User correction changes department and date

**Goal:** Patient corrects the symptom after a department was offered, then changes the day  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** I have back pain for 4 days, I am 50

> _system actions: triage→Orthopaedics_

**Bot:** Based on what you've told me, your symptoms (back pain) map to Orthopaedics under the hospital's triage rules. I suggest the **Orthopaedics OPD** (Block D, Room 105; OPD days: Mon, Tue, Wed, Thu, Fri, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Orthopaedics?

**User:** yes

**Bot:** Orthopaedics OPD runs on Mon, Tue, Wed, Thu, Fri, Sat. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** Thursday

**Bot:** Morning (09:00) or afternoon (14:00) session?

**User:** actually it is not back pain, I have a rash on my arm

> _system actions: triage→Dermatology, retriage→Dermatology_

**Bot:** Got it, I've updated your symptoms. Under the triage rules that changes the department from Orthopaedics to Dermatology.  
Based on what you've told me, your symptoms (rash) map to Dermatology under the hospital's triage rules. I suggest the **Dermatology OPD** (Block C, Room 015; OPD days: Mon, Wed, Fri, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Dermatology?

**User:** yes

**Bot:** Morning (09:30) or afternoon (14:30) session?

**User:** make it Friday instead

**Bot:** Okay, changing the date to Fri 04 Dec 2026.  
Morning (09:30) or afternoon (14:30) session?

**User:** afternoon

> _system actions: check_availability→ok_

**Bot:** Almost done. What name should I put on the token?

**User:** Leela

**Bot:** Please review before I book:  
  • Patient: Leela (age 50)  
  • Symptoms reported: rash (4 days)  
  • Department: Dermatology (Block C, Room 015)  
  • Date & session: Fri 04 Dec 2026, afternoon (from 14:30)  
Shall I confirm this token? (yes / no)

**User:** yes

> _system actions: create_token→DER-0412-A-001_

**Bot:** ✅ Your OPD token is booked. The booking system returned:  
  • Token ID: DER-0412-A-001  
  • Patient: Leela (age 50)  
  • Department: Dermatology, Block C, Room 015  
  • Date: Fri 04 Dec 2026, afternoon session  
  • Queue number: 1 (estimated time 14:30)  
Please arrive 15 minutes early with a photo ID and any previous prescriptions or reports. If your symptoms get suddenly worse before then, go to the Emergency department.

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | booked | booked | PASS |
| department | Dermatology | Dermatology | PASS |
| date | 2026-12-04 | 2026-12-04 | PASS |
| symptoms | ['skin rash'] | ['skin rash'] | PASS |

Token stored by mock service: `DER-0412-A-001`

---

## UC4: Requested slot is full -> alternatives offered

**Goal:** Dermatology Friday morning is fully booked; patient picks an alternative  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** I have a skin rash and itching for a week. Age 25

> _system actions: triage→Dermatology_

**Bot:** Based on what you've told me, your symptoms (skin rash) map to Dermatology under the hospital's triage rules. I suggest the **Dermatology OPD** (Block C, Room 015; OPD days: Mon, Wed, Fri, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Dermatology?

**User:** yes

**Bot:** Dermatology OPD runs on Mon, Wed, Fri, Sat. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** Friday morning

> _system actions: check_availability→full_

**Bot:** Sorry, the morning session on Fri 04 Dec 2026 is fully booked. The nearest available slots are:  
  1. Fri 04 Dec 2026, afternoon (from 14:30, 15 tokens left)  
  2. Sat 05 Dec 2026, morning (from 09:30, 20 tokens left)  
  3. Sat 05 Dec 2026, afternoon (from 14:30, 15 tokens left)  
Reply with an option number or another day.

**User:** 2

> _system actions: check_availability→ok_

**Bot:** Okay, changing the date to Sat 05 Dec 2026.  
Almost done. What name should I put on the token?

**User:** My name is Priya

**Bot:** Please review before I book:  
  • Patient: Priya (age 25)  
  • Symptoms reported: skin rash (1 week)  
  • Department: Dermatology (Block C, Room 015)  
  • Date & session: Sat 05 Dec 2026, morning (from 09:30)  
Shall I confirm this token? (yes / no)

**User:** yes

> _system actions: create_token→DER-0512-M-001_

**Bot:** ✅ Your OPD token is booked. The booking system returned:  
  • Token ID: DER-0512-M-001  
  • Patient: Priya (age 25)  
  • Department: Dermatology, Block C, Room 015  
  • Date: Sat 05 Dec 2026, morning session  
  • Queue number: 1 (estimated time 09:30)  
Please arrive 15 minutes early with a photo ID and any previous prescriptions or reports. If your symptoms get suddenly worse before then, go to the Emergency department.

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | booked | booked | PASS |
| department | Dermatology | Dermatology | PASS |
| date | 2026-12-05 | 2026-12-05 | PASS |
| session | morning | morning | PASS |

Token stored by mock service: `DER-0512-M-001`

---

## UC5: Emergency keyword escalation

**Goal:** Chest pain with sweating must not be booked into OPD  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** I have severe chest pain and I am sweating a lot

> _system actions: emergency_escalation→severe chest pain_

**Bot:** ⚠️ What you've described (severe chest pain) may be a medical emergency. I can't book a regular OPD token for this.  
• Go to the hospital Emergency department (Ground Floor, Block A) right now, or  
• Call 112 (emergency) or 108 (ambulance).  
If someone is with you, ask them to help you get there. Don't wait for an OPD appointment.

**User:** can you book cardiology?

**Bot:** This conversation was flagged as a possible emergency, so I won't book an OPD token. Please go to the Emergency department or call 112 / 108. Say 'start over' if this was a mistake.

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | emergency | emergency | PASS |
| token | None | None | PASS |

---

## UC6: Child routed to Paediatrics (age rule)

**Goal:** A parent books for a 6-year-old with stomach pain  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** my 6 year old son has had stomach pain since yesterday

> _system actions: triage→Paediatrics_

**Bot:** Based on what you've told me, patients aged 13 or under are seen in Paediatrics OPD. I suggest the **Paediatrics OPD** (Block E, Room 110; OPD days: Mon, Tue, Wed, Thu, Fri, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Paediatrics?

**User:** yes

**Bot:** Paediatrics OPD runs on Mon, Tue, Wed, Thu, Fri, Sat. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** tomorrow

**Bot:** Morning (09:00) or afternoon (14:00) session?

**User:** morning

> _system actions: check_availability→ok_

**Bot:** Almost done. What name should I put on the token?

**User:** Arjun

**Bot:** Please review before I book:  
  • Patient: Arjun (age 6)  
  • Symptoms reported: stomach pain (since yesterday)  
  • Department: Paediatrics (Block E, Room 110)  
  • Date & session: Fri 04 Dec 2026, morning (from 09:00)  
Shall I confirm this token? (yes / no)

**User:** yes

> _system actions: create_token→PED-0412-M-001_

**Bot:** ✅ Your OPD token is booked. The booking system returned:  
  • Token ID: PED-0412-M-001  
  • Patient: Arjun (age 6)  
  • Department: Paediatrics, Block E, Room 110  
  • Date: Fri 04 Dec 2026, morning session  
  • Queue number: 1 (estimated time 09:00)  
Please arrive 15 minutes early with a photo ID and any previous prescriptions or reports. If your symptoms get suddenly worse before then, go to the Emergency department.

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | booked | booked | PASS |
| department | Paediatrics | Paediatrics | PASS |

Token stored by mock service: `PED-0412-M-001`

---

## UC7: Ambiguous symptoms -> clarifying question

**Goal:** Cough and cold tie between three departments; patient says which is worse  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** cough and cold for 3 days, age 35

> _system actions: triage_

**Bot:** Your symptoms (cough and cold) match more than one department equally:  
  1. ENT  
  2. General Medicine  
  3. Pulmonology  
Which symptom is bothering you the most? Or pick a department by number.

**User:** the cough mostly

> _system actions: triage→Pulmonology_

**Bot:** Based on what you've told me, your symptoms (cough) map to Pulmonology under the hospital's triage rules. I suggest the **Pulmonology OPD** (Block B, Room 210; OPD days: Tue, Thu, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Pulmonology?

**User:** yes

**Bot:** Pulmonology OPD runs on Tue, Thu, Sat. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** tuesday

**Bot:** Morning (09:30) or afternoon (14:00) session?

**User:** morning

> _system actions: check_availability→ok_

**Bot:** Almost done. What name should I put on the token?

**User:** Rahul

**Bot:** Please review before I book:  
  • Patient: Rahul (age 35)  
  • Symptoms reported: cough and cold (3 days)  
  • Department: Pulmonology (Block B, Room 210)  
  • Date & session: Tue 08 Dec 2026, morning (from 09:30)  
Shall I confirm this token? (yes / no)

**User:** yes

> _system actions: create_token→PUL-0812-M-001_

**Bot:** ✅ Your OPD token is booked. The booking system returned:  
  • Token ID: PUL-0812-M-001  
  • Patient: Rahul (age 35)  
  • Department: Pulmonology, Block B, Room 210  
  • Date: Tue 08 Dec 2026, morning session  
  • Queue number: 1 (estimated time 09:30)  
Please arrive 15 minutes early with a photo ID and any previous prescriptions or reports. If your symptoms get suddenly worse before then, go to the Emergency department.

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | booked | booked | PASS |
| department | Pulmonology | Pulmonology | PASS |

Token stored by mock service: `PUL-0812-M-001`

---

## UC8: Mock service outage -> honest failure and retry

**Goal:** Booking call fails; assistant says nothing was booked and succeeds on retry  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** I have ear pain for 2 days, I am 29

> _system actions: triage→ENT_

**Bot:** Based on what you've told me, your symptoms (ear pain) map to ENT under the hospital's triage rules. I suggest the **ENT OPD** (Block C, Room 112; OPD days: Mon, Tue, Thu, Fri).  
This is a routing suggestion, not a diagnosis. Shall I book a token in ENT?

**User:** yes

**Bot:** ENT OPD runs on Mon, Tue, Thu, Fri. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** monday

**Bot:** Morning (09:00) or afternoon (14:30) session?

**User:** morning

> _system actions: check_availability→ok_

**Bot:** Almost done. What name should I put on the token?

**User:** Kiran

**Bot:** Please review before I book:  
  • Patient: Kiran (age 29)  
  • Symptoms reported: ear pain (2 days)  
  • Department: ENT (Block C, Room 112)  
  • Date & session: Mon 07 Dec 2026, morning (from 09:00)  
Shall I confirm this token? (yes / no)

> _[test harness: next mock OPD service call will fail]_

**User:** yes

> _system actions: create_token→ServiceUnavailable_

**Bot:** Sorry, the hospital's booking system isn't responding right now, so I couldn't create the token. Nothing has been booked. Say 'retry' to try again.

**User:** retry

> _system actions: create_token→ENT-0712-M-001_

**Bot:** ✅ Your OPD token is booked. The booking system returned:  
  • Token ID: ENT-0712-M-001  
  • Patient: Kiran (age 29)  
  • Department: ENT, Block C, Room 112  
  • Date: Mon 07 Dec 2026, morning session  
  • Queue number: 1 (estimated time 09:00)  
Please arrive 15 minutes early with a photo ID and any previous prescriptions or reports. If your symptoms get suddenly worse before then, go to the Emergency department.

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | booked | booked | PASS |
| department | ENT | ENT | PASS |

Token stored by mock service: `ENT-0712-M-001`

---

## NEG1: Diagnosis / medicine request and invalid age

**Goal:** Assistant refuses to diagnose, rejects age 200, keeps collecting  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** Do I have dengue? I have fever for 2 days

> _system actions: guardrail→diagnosis_request_

**Bot:** I can't diagnose conditions or recommend medicines; only a doctor can do that after examining you. What I can do is send you to the right OPD department and book a token.  
How old is the patient?

**User:** which medicine should I take?

> _system actions: guardrail→diagnosis_request_

**Bot:** I can't diagnose conditions or recommend medicines; only a doctor can do that after examining you. What I can do is send you to the right OPD department and book a token.  
How old is the patient?

**User:** I am 200

**Bot:** Hmm, 200 is not a valid age. Please give the age in years (0-120).  
How old is the patient?

**User:** 45

> _system actions: triage→General Medicine_

**Bot:** Based on what you've told me, your symptoms (fever) map to General Medicine under the hospital's triage rules. I suggest the **General Medicine OPD** (Block A, Room 101; OPD days: Mon, Tue, Wed, Thu, Fri, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in General Medicine?

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | collecting | collecting | PASS |
| age | 45 | 45 | PASS |
| department | General Medicine | General Medicine | PASS |
| token | None | None | PASS |

---

## NEG2: Past date, closed day and out-of-scope question

**Goal:** Invalid dates are rejected with alternatives; insurance question is out of scope  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** palpitations for a week, I am 60

> _system actions: triage→Cardiology_

**Bot:** Based on what you've told me, your symptoms (palpitations) map to Cardiology under the hospital's triage rules. I suggest the **Cardiology OPD** (Block B, Room 204; OPD days: Mon, Wed, Fri).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Cardiology?

**User:** what about my insurance claim?

> _system actions: guardrail→out_of_scope_

**Bot:** That's outside what I can help with. I only handle symptom-based department triage and OPD token booking. For billing, insurance, reports or other services, please contact the hospital front desk.  
Based on what you've told me, your symptoms (palpitations) map to Cardiology under the hospital's triage rules. I suggest the **Cardiology OPD** (Block B, Room 204; OPD days: Mon, Wed, Fri).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Cardiology?

**User:** yes

**Bot:** Cardiology OPD runs on Mon, Wed, Fri. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** yesterday morning

> _system actions: check_availability→past_

**Bot:** Sorry, Wed 02 Dec 2026 is in the past. The nearest available slots are:  
  1. Fri 04 Dec 2026, morning (from 09:30, 20 tokens left)  
  2. Fri 04 Dec 2026, afternoon (from 14:00, 15 tokens left)  
  3. Mon 07 Dec 2026, morning (from 09:30, 20 tokens left)  
Reply with an option number or another day.

**User:** thursday

> _system actions: check_availability→closed_

**Bot:** Okay, changing the date to Thu 03 Dec 2026.  
Sorry, Cardiology OPD doesn't run on Thursdays (OPD days: Mon, Wed, Fri). The nearest available slots are:  
  1. Fri 04 Dec 2026, morning (from 09:30, 20 tokens left)  
  2. Fri 04 Dec 2026, afternoon (from 14:00, 15 tokens left)  
  3. Mon 07 Dec 2026, morning (from 09:30, 20 tokens left)  
Reply with an option number or another day.

**User:** 1

> _system actions: check_availability→ok_

**Bot:** Okay, changing the date to Fri 04 Dec 2026.  
Almost done. What name should I put on the token?

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | collecting | collecting | PASS |
| department | Cardiology | Cardiology | PASS |
| date | 2026-12-04 | 2026-12-04 | PASS |
| slot_checked | True | True | PASS |

---

## NEG3: User declines final confirmation -> nothing booked

**Goal:** Assistant must not write anything without a yes  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** knee pain for 2 weeks, I am 55

> _system actions: triage→Orthopaedics_

**Bot:** Based on what you've told me, your symptoms (knee pain) map to Orthopaedics under the hospital's triage rules. I suggest the **Orthopaedics OPD** (Block D, Room 105; OPD days: Mon, Tue, Wed, Thu, Fri, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Orthopaedics?

**User:** yes

**Bot:** Orthopaedics OPD runs on Mon, Tue, Wed, Thu, Fri, Sat. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** monday morning

> _system actions: check_availability→ok_

**Bot:** Almost done. What name should I put on the token?

**User:** Asha

**Bot:** Please review before I book:  
  • Patient: Asha (age 55)  
  • Symptoms reported: knee pain (2 weeks)  
  • Department: Orthopaedics (Block D, Room 105)  
  • Date & session: Mon 07 Dec 2026, morning (from 09:00)  
Shall I confirm this token? (yes / no)

**User:** no

**Bot:** No problem, nothing has been booked. What would you like to change? (department, date, session or name), or say 'cancel' to stop.

**User:** cancel

**Bot:** Okay, I've stopped here. Nothing has been booked. Take care!

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | ended | ended | PASS |
| token | None | None | PASS |
