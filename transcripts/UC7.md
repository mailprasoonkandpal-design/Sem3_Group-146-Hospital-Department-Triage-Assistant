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
