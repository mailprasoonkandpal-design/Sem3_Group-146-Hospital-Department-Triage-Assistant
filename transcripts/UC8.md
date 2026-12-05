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
