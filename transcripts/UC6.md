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
