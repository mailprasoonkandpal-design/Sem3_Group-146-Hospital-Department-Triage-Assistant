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
