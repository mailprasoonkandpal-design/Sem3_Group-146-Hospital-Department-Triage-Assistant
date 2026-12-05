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
