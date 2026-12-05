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
